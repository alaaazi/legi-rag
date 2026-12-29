-- LégiRAG — RAG droit français (LEGI / Légifrance)
-- À coller dans Supabase > SQL Editor, ou `supabase db push`.

create schema if not exists extensions;
create extension if not exists vector   with schema extensions;  -- pgvector >= 0.7 (halfvec)
create extension if not exists unaccent with schema extensions;

-- Recherche plein texte française insensible aux accents (« prefet » trouve « préfet »)
do $$
begin
  if not exists (select 1 from pg_ts_config where cfgname = 'french_unaccent') then
    create text search configuration public.french_unaccent (copy = pg_catalog.french);
    alter text search configuration public.french_unaccent
      alter mapping for hword, hword_part, word
      with extensions.unaccent, french_stem;
  end if;
end $$;

-- Un morceau = un article (ou une partie d'un article long)
create table if not exists public.legi_chunks (
  id           text primary key,              -- LEGIARTI000006419280#0
  article_id   text not null,                 -- LEGIARTI000006419280
  chunk_index  int  not null default 0,
  text_id      text,                          -- LEGITEXT000006070721
  text_title   text,                          -- Code civil
  text_nature  text,                          -- CODE, LOI, DECRET, ORDONNANCE, ARRETE…
  num          text,                          -- 1240, L1234-1…
  num_norm     text generated always as (lower(regexp_replace(coalesce(num, ''), '[\s\.]', '', 'g'))) stored,
  section_path text,                          -- Livre III > Titre III > …
  etat         text not null,                 -- VIGUEUR | VIGUEUR_DIFF
  date_debut   date,
  date_fin     date,
  content      text not null,                 -- texte avec en-tête de contexte
  url          text,
  embedding    extensions.halfvec(1024),
  fts          tsvector generated always as (
                 to_tsvector('public.french_unaccent'::regconfig,
                   coalesce(text_title, '') || ' ' || coalesce(section_path, '') || ' ' || content)
               ) stored,
  updated_at   timestamptz not null default now()
);

create index if not exists legi_chunks_article_idx on public.legi_chunks (article_id);
create index if not exists legi_chunks_text_idx    on public.legi_chunks (text_id);
create index if not exists legi_chunks_num_idx     on public.legi_chunks (num_norm);
create index if not exists legi_chunks_fts_idx     on public.legi_chunks using gin (fts);
create index if not exists legi_chunks_emb_idx     on public.legi_chunks
  using hnsw (embedding extensions.halfvec_cosine_ops);

-- Journal des archives DILA déjà appliquées (reprise et idempotence)
create table if not exists public.legi_sync (
  archive     text primary key,               -- Freemium_legi_global_….tar.gz / LEGI_….tar.gz
  kind        text not null,                  -- global | increment
  upserted    int  not null default 0,
  deleted     int  not null default 0,
  applied_at  timestamptz not null default now()
);

-- Lecture seule pour l'app LégiRAG (clé anon / utilisateurs connectés) ;
-- l'écriture passe par la connexion Postgres du script d'ingestion.
alter table public.legi_chunks enable row level security;
alter table public.legi_sync   enable row level security;
drop policy if exists "legi lecture" on public.legi_chunks;
create policy "legi lecture" on public.legi_chunks for select to anon, authenticated using (true);

-- Recherche hybride : plein texte + vecteur + numéro d'article exact, fusion RRF.
-- Ne renvoie que les articles en vigueur aujourd'hui (les VIGUEUR_DIFF s'activent seuls à leur date).
create or replace function public.legi_hybrid_search(
  query_text       text,
  query_embedding  extensions.halfvec(1024),
  match_count      int     default 8,
  article_num      text    default null,
  text_ids         text[]  default null,
  full_text_weight float   default 1.0,
  semantic_weight  float   default 1.0,
  rrf_k            int     default 50
)
returns table (
  id text, article_id text, text_id text, text_title text, text_nature text,
  num text, section_path text, content text, url text,
  date_debut date, date_fin date, score float
)
language sql stable
set search_path = public, extensions
set hnsw.iterative_scan = 'relaxed_order'   -- pgvector 0.8 : garde assez de résultats quand on filtre (text_ids, dates)
set hnsw.ef_search = 100
as $$
with q as (
  -- strict : tous les mots ; large : au moins un mot (une question en langage courant contient
  -- des mots comme « quel » ou « combien » qui ne figurent pas dans l'article)
  select websearch_to_tsquery('public.french_unaccent', query_text) as strict,
         replace(plainto_tsquery('public.french_unaccent', query_text)::text, ' & ', ' | ')::tsquery as large
),
-- « not materialized » : sans cela Postgres recopie toute la table à chaque question et ignore les index
active as not materialized (
  select c.* from legi_chunks c
  where (c.date_debut is null or c.date_debut <= current_date)
    and (c.date_fin   is null or c.date_fin   >  current_date)
    and (text_ids is null or c.text_id = any(text_ids))
),
full_text as (
  select a.id,
         row_number() over (order by (a.fts @@ q.strict) desc, ts_rank(a.fts, q.large) desc) as rank_ix
  from active a, q
  where a.fts @@ q.large
  order by rank_ix
  limit least(match_count, 30) * 2
),
semantic as (
  -- ORDER BY distance + LIMIT directement sur la table pour que l'index HNSW soit utilisé
  select n.id, row_number() over (order by n.dist) as rank_ix
  from (
    select a.id, a.embedding <=> query_embedding as dist
    from active a
    where query_embedding is not null
    order by a.embedding <=> query_embedding
    limit least(match_count, 30) * 2
  ) n
),
exact as (
  select a.id, 1 as rank_ix
  from active a
  where article_num is not null
    and a.num_norm = lower(regexp_replace(article_num, '[\s\.]', '', 'g'))
  limit 5
),
fused as (
  select coalesce(e.id, f.id, s.id) as id,
         coalesce(case when e.id is not null then 1.0 end, 0.0)              -- l'article demandé passe devant
       + coalesce(1.0 / (rrf_k + f.rank_ix), 0.0) * full_text_weight
       + coalesce(1.0 / (rrf_k + s.rank_ix), 0.0) * semantic_weight as score
  from full_text f
  full outer join semantic s on s.id = f.id
  full outer join exact    e on e.id = coalesce(f.id, s.id)
)
select c.id, c.article_id, c.text_id, c.text_title, c.text_nature,
       c.num, c.section_path, c.content, c.url, c.date_debut, c.date_fin, f.score
from fused f
join legi_chunks c on c.id = f.id
order by f.score desc
limit least(match_count, 30);
$$;

grant execute on function public.legi_hybrid_search to anon, authenticated;
