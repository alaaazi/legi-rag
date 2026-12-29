-- Jurisprudence, numéros d'articles normalisés, garde-fou sur le modèle d'embedding, fusion corrigée.

-- 1. Articles -----------------------------------------------------------------------------------------
-- Toutes les lignes sont réécrites : sans l'index vectoriel, puis recréation en une fois, c'est bien plus rapide.
drop index if exists public.legi_chunks_emb_idx;

-- Empreinte du texte : un extrait inchangé n'est pas recalculé (coût et durée des embeddings).
alter table public.legi_chunks add column if not exists content_hash text;
update public.legi_chunks set content_hash = encode(sha256(convert_to(content, 'UTF8')), 'hex')
where content_hash is null;

-- Même règle que normalize_num() en Python : « R.* 123-4 » → « r123-4 », « 1er » → « 1 ».
alter table public.legi_chunks drop column if exists num_norm;
alter table public.legi_chunks add column num_norm text generated always as (
  regexp_replace(lower(regexp_replace(coalesce(num, ''), '[\s.*]', '', 'g')), '^(\d+)er$', '\1')
) stored;
create index if not exists legi_chunks_num_idx on public.legi_chunks (num_norm, text_id);
create index if not exists legi_chunks_emb_idx on public.legi_chunks
  using hnsw (embedding extensions.halfvec_cosine_ops);

-- 2. Décisions de justice -----------------------------------------------------------------------------
-- Aucune colonne pour les magistrats, greffiers ou avocats : c'est un choix (docs/adr/0004).
create table if not exists public.juri_chunks (
  id            text primary key,              -- JURITEXT000054392422#0
  decision_id   text not null,
  chunk_index   int  not null default 0,
  fund          text not null check (fund in ('cass', 'inca', 'capp')),
  title         text not null,
  jurisdiction  text not null,
  formation     text,
  decision_date date,
  solution      text,
  case_numbers  text[] not null default '{}',  -- 24-50.029
  ecli          text,
  published     boolean not null default false,
  content       text not null,
  content_hash  text not null,
  url           text not null,
  embedding     extensions.halfvec(1024) not null,
  fts           tsvector generated always as (
                  to_tsvector('public.french_unaccent'::regconfig, content)
                ) stored,
  updated_at    timestamptz not null default now()
);
create index if not exists juri_chunks_decision_idx on public.juri_chunks (decision_id);
create index if not exists juri_chunks_filter_idx   on public.juri_chunks (jurisdiction, decision_date);
create index if not exists juri_chunks_number_idx   on public.juri_chunks using gin (case_numbers);
create index if not exists juri_chunks_fts_idx      on public.juri_chunks using gin (fts);
create index if not exists juri_chunks_emb_idx      on public.juri_chunks
  using hnsw (embedding extensions.halfvec_cosine_ops);

alter table public.juri_chunks enable row level security;
drop policy if exists "juri lecture" on public.juri_chunks;
create policy "juri lecture" on public.juri_chunks for select to anon, authenticated using (true);

-- 3. Suivi --------------------------------------------------------------------------------------------
alter table public.legi_sync add column if not exists fund text not null default 'legi';

-- Deux modèles d'embedding de même dimension ne sont pas comparables : on retient celui de l'index.
create table if not exists public.index_meta (key text primary key, value text not null);
alter table public.index_meta enable row level security;

-- 4. Recherche d'articles -----------------------------------------------------------------------------
-- Même signature qu'en 001 (l'app l'appelle en RPC). Deux corrections :
--   * le plein texte pèse moitié moins que le sens : à poids égal, un mot courant de la question faisait
--     remonter du bruit devant le bon article (mesures dans docs/evaluation.md) ;
--   * à numéro égal dans plusieurs codes, le plus proche de la question passe devant.
-- ef_search = 400 : l'index retrouve 99 % des plus proches voisins, contre 95 % à 100, pour 16 ms de plus.
create or replace function public.legi_hybrid_search(
  query_text       text,
  query_embedding  extensions.halfvec(1024),
  match_count      int     default 8,
  article_num      text    default null,
  text_ids         text[]  default null,
  full_text_weight float   default 0.5,
  semantic_weight  float   default 1.0,
  rrf_k            int     default 20
)
returns table (
  id text, article_id text, text_id text, text_title text, text_nature text,
  num text, section_path text, content text, url text,
  date_debut date, date_fin date, score float
)
language sql stable
set search_path = public, extensions
set hnsw.iterative_scan = 'relaxed_order'
set hnsw.ef_search = 400
as $$
with q as (
  select replace(plainto_tsquery('public.french_unaccent', query_text)::text, ' & ', ' | ')::tsquery as terms
),
active as not materialized (
  select c.* from legi_chunks c
  where (c.date_debut is null or c.date_debut <= current_date)
    and (c.date_fin   is null or c.date_fin   >  current_date)
    and (text_ids is null or c.text_id = any(text_ids))
),
full_text as (
  select t.id, row_number() over (order by t.rank desc, t.id) as rank_ix
  from (
    select a.id, ts_rank(a.fts, q.terms, 1) as rank
    from active a, q where a.fts @@ q.terms
    order by rank desc, a.id
    limit least(match_count, 30) * 2
  ) t
),
semantic as (
  select n.id, row_number() over (order by n.dist) as rank_ix
  from (
    select a.id, a.embedding <=> query_embedding as dist
    from active a where query_embedding is not null
    order by a.embedding <=> query_embedding
    limit least(match_count, 30) * 2
  ) n
),
exact as (
  select a.id from active a
  where article_num is not null
    and a.num_norm = regexp_replace(lower(regexp_replace(article_num, '[\s.*]', '', 'g')), '^(\d+)er$', '\1')
  order by a.embedding <=> query_embedding nulls last, a.id
  limit 5
),
fused as (
  select coalesce(e.id, f.id, s.id) as id,
         case when e.id is not null then 1.0 else 0.0 end
       + coalesce(full_text_weight / (rrf_k + f.rank_ix), 0.0)
       + coalesce(semantic_weight  / (rrf_k + s.rank_ix), 0.0) as score
  from full_text f
  full outer join semantic s on s.id = f.id
  full outer join exact    e on e.id = coalesce(f.id, s.id)
)
select c.id, c.article_id, c.text_id, c.text_title, c.text_nature,
       c.num, c.section_path, c.content, c.url, c.date_debut, c.date_fin, f.score
from fused f join legi_chunks c on c.id = f.id
order by f.score desc, c.id
limit least(match_count, 30);
$$;

-- 5. Recherche de décisions ---------------------------------------------------------------------------
-- Une ligne par décision : son meilleur extrait.
create or replace function public.juri_hybrid_search(
  query_text          text,
  query_embedding     extensions.halfvec(1024),
  match_count         int   default 4,
  jurisdiction_filter text  default null,
  decided_since       date  default null,
  full_text_weight    float default 0.5,
  semantic_weight     float default 1.0,
  rrf_k               int   default 20
)
returns table (
  id text, decision_id text, title text, jurisdiction text, case_numbers text[],
  content text, url text, decision_date date, score float
)
language sql stable
set search_path = public, extensions
set hnsw.iterative_scan = 'relaxed_order'
set hnsw.ef_search = 400
as $$
with q as (
  select replace(plainto_tsquery('public.french_unaccent', query_text)::text, ' & ', ' | ')::tsquery as terms
),
active as not materialized (
  select c.* from juri_chunks c
  where (jurisdiction_filter is null or c.jurisdiction = jurisdiction_filter)
    and (decided_since is null or c.decision_date >= decided_since)
),
full_text as (
  select t.id, row_number() over (order by t.rank desc, t.id) as rank_ix
  from (
    select a.id, ts_rank(a.fts, q.terms, 1) as rank
    from active a, q where a.fts @@ q.terms
    order by rank desc, a.id
    limit least(match_count, 30) * 4
  ) t
),
semantic as (
  select n.id, row_number() over (order by n.dist) as rank_ix
  from (
    select a.id, a.embedding <=> query_embedding as dist
    from active a where query_embedding is not null
    order by a.embedding <=> query_embedding
    limit least(match_count, 30) * 4
  ) n
),
fused as (
  select coalesce(f.id, s.id) as id,
         coalesce(full_text_weight / (rrf_k + f.rank_ix), 0.0)
       + coalesce(semantic_weight  / (rrf_k + s.rank_ix), 0.0) as score
  from full_text f full outer join semantic s on s.id = f.id
),
best as (
  select distinct on (c.decision_id) c.*, f.score
  from fused f join juri_chunks c on c.id = f.id
  order by c.decision_id, f.score desc
)
select b.id, b.decision_id, b.title, b.jurisdiction, b.case_numbers, b.content, b.url, b.decision_date, b.score
from best b order by b.score desc, b.id
limit least(match_count, 30);
$$;

grant execute on function public.legi_hybrid_search to anon, authenticated;
grant execute on function public.juri_hybrid_search to anon, authenticated;
