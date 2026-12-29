"""Accès à Postgres (Supabase ou autre) : recherche, écriture de l'index, migrations.

Chaque méthode emprunte une connexion pour ses requêtes et la rend aussitôt : aucune n'est retenue
pendant un appel à un modèle d'IA.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import Any, cast

from psycopg import Connection, sql
from psycopg_pool import ConnectionPool

from legi_rag.config import Settings
from legi_rag.domain.codes import BY_ID
from legi_rag.domain.models import Chunk, Decision, Fund, Passage, SourceKind
from legi_rag.domain.ports import ArticleMatch, Vector
from legi_rag.domain.references import normalize_num
from legi_rag.ingestion.dila import Archive, parse_archive_name

Pool = ConnectionPool[Connection[tuple[Any, ...]]]

_LEGI_COLUMNS = (
    "id", "article_id", "chunk_index", "text_id", "text_title", "text_nature", "num", "section_path",
    "etat", "date_debut", "date_fin", "content", "content_hash", "url", "embedding",
)  # fmt: skip
_JURI_COLUMNS = (
    "id", "decision_id", "chunk_index", "fund", "title", "jurisdiction", "formation", "decision_date",
    "solution", "case_numbers", "ecli", "published", "content", "content_hash", "url", "embedding",
)  # fmt: skip


class EmbeddingModelMismatchError(RuntimeError):
    """L'index a été construit avec un autre modèle : les résultats n'auraient aucun sens."""


def create_pool(settings: Settings) -> Pool:
    kwargs: dict[str, Any] = dict(settings.database_connect_args)
    if not settings.database_prepared_statements:
        kwargs["prepare_threshold"] = None
    return ConnectionPool(
        settings.database_url.get_secret_value(),
        min_size=1,
        max_size=settings.database_pool_size,
        kwargs=kwargs,
        timeout=15,
        open=True,
    )


def _vector(values: Vector | None) -> str | None:
    return None if values is None else "[" + ",".join(f"{x:.6f}" for x in values) + "]"


def _table(fund: Fund) -> tuple[sql.Identifier, sql.Identifier]:
    """Table des extraits et colonne qui identifie le document."""
    if fund.is_case_law:
        return sql.Identifier("public", "juri_chunks"), sql.Identifier("decision_id")
    return sql.Identifier("public", "legi_chunks"), sql.Identifier("article_id")


def _text_name(text_id: str | None, title: str | None) -> str:
    known = BY_ID.get(text_id or "")
    return known.name if known else (title or text_id or "Texte")


def _row(chunk: Chunk, vector: Vector | None) -> tuple[Any, ...]:
    d = chunk.document
    common = (chunk.content, chunk.content_hash, d.url, _vector(vector))
    if isinstance(d, Decision):
        return (
            chunk.id, d.id, chunk.index, d.fund.value, d.title, d.jurisdiction, d.formation, d.date,
            d.solution, list(d.case_numbers), d.ecli, d.published, *common,
        )  # fmt: skip
    return (
        chunk.id, d.id, chunk.index, d.text_id, d.text_title, d.text_nature, d.num,
        " > ".join(d.section_path), d.state, d.start_date, d.end_date, *common,
    )  # fmt: skip


class PostgresPassageRepository:
    """Lecture : recherche hybride et accès direct par numéro."""

    def __init__(self, pool: Pool) -> None:
        self._pool = pool

    def check_embedding_model(self, name: str) -> None:
        with self._pool.connection() as conn:
            _check_model(conn, name)

    def find_articles(
        self, key: str, text_id: str | None, *, limit: int = 3, include_future: bool = False
    ) -> list[ArticleMatch]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                """
                select id, article_id, text_id, text_title, num, content, url, date_debut, date_fin,
                       date_debut is null or date_debut <= current_date as in_force
                from public.legi_chunks
                where num_norm = %(key)s and chunk_index = 0
                  and (%(text_id)s::text is null or text_id = %(text_id)s)
                  and (date_fin is null or date_fin > current_date)
                  and (%(future)s or date_debut is null or date_debut <= current_date)
                order by in_force desc, date_debut, id
                limit %(limit)s
                """,
                {"key": normalize_num(key), "text_id": text_id, "future": include_future, "limit": limit},
            ).fetchall()
        return [
            ArticleMatch(
                Passage(
                    chunk_id=r[0], document_id=r[1], kind=SourceKind.ARTICLE, title=_text_name(r[2], r[3]),
                    number=r[4], content=r[5], url=r[6], date=r[7], score=1.0, text_id=r[2],
                ),
                in_force=r[9],
                end_date=r[8].isoformat() if r[8] and r[8].year < 2900 else None,
            )
            for r in rows
        ]  # fmt: skip

    def cited_articles(self, references: Sequence[tuple[str, str]]) -> dict[tuple[str, str], Passage]:
        if not references:
            return {}
        with self._pool.connection() as conn:
            rows = conn.execute(
                """
                select c.id, c.article_id, c.text_id, c.text_title, c.num, c.content, c.url, c.date_debut,
                       c.num_norm
                from unnest(%s::text[], %s::text[]) as wanted(num, text_id)
                join public.legi_chunks c on c.num_norm = wanted.num and c.text_id = wanted.text_id
                where c.chunk_index = 0
                  and (c.date_debut is null or c.date_debut <= current_date)
                  and (c.date_fin is null or c.date_fin > current_date)
                """,
                ([num for num, _ in references], [text_id for _, text_id in references]),
            ).fetchall()
        return {
            (r[8], r[2]): Passage(
                chunk_id=r[0], document_id=r[1], kind=SourceKind.ARTICLE, title=_text_name(r[2], r[3]),
                number=r[4], content=r[5], url=r[6], date=r[7], score=0.0, text_id=r[2],
            )
            for r in rows
        }  # fmt: skip

    def search_articles(
        self, query: str, vector: Vector | None, k: int, text_ids: Sequence[str] | None = None
    ) -> list[Passage]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                "select id, article_id, text_id, text_title, num, content, url, date_debut, score "
                "from public.legi_hybrid_search(%s, %s::extensions.halfvec, %s, null, %s)",
                (query, _vector(vector), k, list(text_ids) if text_ids else None),
            ).fetchall()
        return [
            Passage(
                chunk_id=r[0], document_id=r[1], kind=SourceKind.ARTICLE, title=_text_name(r[2], r[3]),
                number=r[4], content=r[5], url=r[6], date=r[7], score=r[8], text_id=r[2],
            )
            for r in rows
        ]  # fmt: skip

    def search_decisions(
        self, query: str, vector: Vector | None, k: int, jurisdiction: str | None = None
    ) -> list[Passage]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                "select id, decision_id, title, case_numbers, content, url, decision_date, score "
                "from public.juri_hybrid_search(%s, %s::extensions.halfvec, %s, %s)",
                (query, _vector(vector), k, jurisdiction),
            ).fetchall()
        return [_decision_passage(r) for r in rows]

    def find_decision(self, case_number: str) -> Passage | None:
        with self._pool.connection() as conn:
            row = conn.execute(
                "select id, decision_id, title, case_numbers, content, url, decision_date, 1.0 "
                "from public.juri_chunks where case_numbers @> array[%s]::text[] "
                "order by published desc, decision_date desc, chunk_index limit 1",
                (case_number,),
            ).fetchone()
        return _decision_passage(row) if row else None

    def indexed_text_ids(self) -> set[str]:
        with self._pool.connection() as conn:
            rows = conn.execute("select distinct text_id from public.legi_chunks where text_id is not null")
            return {r[0] for r in rows}

    def indexed_funds(self) -> set[Fund]:
        with self._pool.connection() as conn:
            return {Fund(r[0]) for r in conn.execute("select distinct fund from public.juri_chunks")}


def _decision_passage(r: tuple[Any, ...]) -> Passage:
    return Passage(
        chunk_id=r[0], document_id=r[1], kind=SourceKind.DECISION, title=r[2],
        number=r[3][0] if r[3] else None, content=r[4], url=r[5], date=r[6], score=float(r[7]),
    )  # fmt: skip


class PostgresIndexStore:
    """Écriture : utilisée uniquement par l'ingestion."""

    def __init__(self, pool: Pool) -> None:
        self._pool = pool

    def bind_embedding_model(self, name: str) -> None:
        """Associe l'index à un modèle au premier chargement, puis refuse tout autre modèle."""
        with self._pool.connection() as conn:
            conn.execute(
                "insert into public.index_meta values ('embedding_model', %s) on conflict (key) do nothing",
                (name,),
            )
            _check_model(conn, name)

    def applied_archives(self, fund: Fund) -> list[Archive]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                "select archive, kind from public.legi_sync where fund = %s order by archive", (fund.value,)
            ).fetchall()
        archives = []
        for name, kind in rows:
            parsed = parse_archive_name(name)
            archives.append(parsed or Archive(name, fund, "", kind == "global"))
        return archives

    def mark_applied(self, name: str, fund: Fund, *, is_global: bool, upserted: int, deleted: int) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                "insert into public.legi_sync (archive, kind, fund, upserted, deleted) "
                "values (%s, %s, %s, %s, %s) on conflict (archive) do update set "
                "upserted = excluded.upserted, deleted = excluded.deleted, applied_at = now()",
                (name, "global" if is_global else "increment", fund.value, upserted, deleted),
            )

    def content_hashes(self, fund: Fund, chunk_ids: Sequence[str]) -> dict[str, str]:
        table, _ = _table(fund)
        query = sql.SQL(
            "select id, content_hash from {} "
            "where id = any(%s) and content_hash is not null and embedding is not null"
        ).format(table)
        with self._pool.connection() as conn:
            return dict(conn.execute(query, (list(chunk_ids),)).fetchall())

    def save(
        self, fund: Fund, chunks: Sequence[Chunk], vectors: dict[str, Vector], deleted: Collection[str]
    ) -> int:
        """Écrit un lot en une transaction. Un extrait sans vecteur garde celui déjà en base."""
        table, document_id = _table(fund)
        columns = _JURI_COLUMNS if fund.is_case_law else _LEGI_COLUMNS
        kept = [c for c in chunks if c.id not in vectors]
        new = [c for c in chunks if c.id in vectors]
        assignments = sql.SQL(", ").join(
            sql.SQL("{0} = excluded.{0}").format(sql.Identifier(c)) for c in columns if c != "id"
        )
        insert = sql.SQL(
            "insert into {} ({}, updated_at) values ({}, now()) "
            "on conflict (id) do update set {}, updated_at = now()"
        ).format(
            table,
            sql.SQL(", ").join(map(sql.Identifier, columns)),
            sql.SQL(", ").join(sql.SQL("%s::extensions.halfvec" if c == "embedding" else "%s") for c in columns),
            assignments,
        )
        metadata = [c for c in columns if c not in ("id", "content", "content_hash", "embedding")]
        refresh = sql.SQL("update {} set {}, updated_at = now() where id = %s").format(
            table, sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in metadata)
        )
        with self._pool.connection() as conn, conn.cursor() as cur:
            if chunks:  # un document raccourci ne doit pas garder ses anciens extraits
                cur.execute(
                    sql.SQL("delete from {} where {} = any(%s) and id <> all(%s)").format(table, document_id),
                    (list({c.document.id for c in chunks}), [c.id for c in chunks]),
                )
            if new:
                cur.executemany(insert, [_row(c, vectors[c.id]) for c in new])
            if kept:
                rows = []
                for chunk in kept:
                    values = dict(zip(columns, _row(chunk, None), strict=True))
                    rows.append((*(values[c] for c in metadata), chunk.id))
                cur.executemany(refresh, rows)
            if not deleted:
                return 0
            query = sql.SQL(
                "with gone as (delete from {0} where {1} = any(%s) returning {1}) "
                "select count(distinct {1}) from gone"
            ).format(table, document_id)
            cur.execute(query, (list(deleted),))
            row = cur.fetchone()
            return int(row[0]) if row else 0

    def now(self) -> dt.datetime:
        with self._pool.connection() as conn:
            row = conn.execute("select clock_timestamp()").fetchone()
        return cast("tuple[dt.datetime]", row)[0]

    def prune(self, fund: Fund, not_seen_since: dt.datetime) -> int:
        table, document_id = _table(fund)
        only_fund = sql.SQL("and fund = {}").format(sql.Literal(fund.value)) if fund.is_case_law else sql.SQL("")
        query = sql.SQL(
            "with gone as (delete from {} where updated_at < %s {} returning {}) "
            "select count(distinct {}) from gone"
        ).format(table, only_fund, document_id, document_id)
        with self._pool.connection() as conn:
            row = conn.execute(query, (not_seen_since,)).fetchone()
        return int(row[0]) if row else 0

    def stats(self) -> dict[str, Any]:
        with self._pool.connection() as conn:
            articles = conn.execute(
                "select text_id, min(text_title), count(distinct article_id), count(*) from public.legi_chunks "
                "group by text_id order by 3 desc"
            ).fetchall()
            decisions = conn.execute(
                "select fund, count(distinct decision_id), count(*), min(decision_date), max(decision_date) "
                "from public.juri_chunks group by fund order by fund"
            ).fetchall()
            last = conn.execute(
                "select distinct on (fund) fund, archive from public.legi_sync "
                "order by fund, substring(archive from '\\d{8}-\\d{6}') desc"
            ).fetchall()
            size = conn.execute(
                "select pg_size_pretty(pg_total_relation_size('public.legi_chunks') "
                "+ pg_total_relation_size('public.juri_chunks'))"
            ).fetchone()
            model = conn.execute("select value from public.index_meta where key = 'embedding_model'").fetchone()
        return {
            "modele_embedding": model[0] if model else None,
            "taille": size[0] if size else None,
            "textes": [{"texte": _text_name(r[0], r[1]), "articles": r[2], "extraits": r[3]} for r in articles],
            "jurisprudence": [
                {"fonds": r[0], "decisions": r[1], "extraits": r[2], "du": str(r[3]), "au": str(r[4])}
                for r in decisions
            ],
            "dernieres_archives": dict(last),
        }


def _check_model(conn: Connection[tuple[Any, ...]], name: str) -> None:
    row = conn.execute("select value from public.index_meta where key = 'embedding_model'").fetchone()
    if row and row[0] != name:
        raise EmbeddingModelMismatchError(
            f"l'index utilise « {row[0]} », la configuration demande « {name} » : "
            "remettez EMBEDDER à sa valeur d'origine ou réindexez dans une base vide"
        )


def migrate(pool: Pool, directory: Path) -> list[str]:
    """Applique, dans l'ordre et une seule fois, les fichiers SQL du dossier. Rend ceux appliqués."""
    applied: list[str] = []
    with pool.connection() as conn:
        conn.execute(
            "create table if not exists public.legi_migrations "
            "(name text primary key, applied_at timestamptz not null default now())"
        )
        conn.execute("alter table public.legi_migrations enable row level security")
        done = {r[0] for r in conn.execute("select name from public.legi_migrations")}
        for file in sorted(directory.glob("*.sql")):
            if file.name in done:
                continue
            conn.execute(file.read_bytes())
            conn.execute("insert into public.legi_migrations (name) values (%s)", (file.name,))
            applied.append(file.name)
    return applied


__all__ = [
    "EmbeddingModelMismatchError",
    "PostgresIndexStore",
    "PostgresPassageRepository",
    "create_pool",
    "migrate",
]
