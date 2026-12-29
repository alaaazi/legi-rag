"""Base Postgres jetable : le contenu du schéma public est effacé avant chaque test."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from psycopg_pool import PoolTimeout

from builders import FakeEmbedder
from legi_rag.adapters.postgres import (
    Pool,
    PostgresIndexStore,
    PostgresPassageRepository,
    create_pool,
    migrate,
)
from legi_rag.config import Settings
from legi_rag.ingestion.pipeline import IngestionPipeline

MIGRATIONS = Path(__file__).parents[2] / "supabase" / "migrations"
TEST_URL = os.getenv("TEST_DATABASE_URL")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "integration" in item.path.parts:
            item.add_marker(pytest.mark.integration)
            if not TEST_URL:
                item.add_marker(pytest.mark.skip(reason="TEST_DATABASE_URL non définie"))


@pytest.fixture(scope="session")
def pool() -> Iterator[Pool]:
    settings = Settings(
        _env_file=None,
        DATABASE_URL=TEST_URL,
        database_pool_size=1,
        database_prepared_statements=False,
    )
    pool = create_pool(settings)
    try:
        with pool.connection(timeout=10) as conn:
            row = conn.execute("select to_regclass('public.legi_chunks')").fetchone()
            rows = conn.execute("select count(*) from public.legi_chunks").fetchone() if row and row[0] else None
    except PoolTimeout:
        pytest.fail("TEST_DATABASE_URL est définie mais la base ne répond pas")
    if rows and rows[0] > 1000:
        pytest.exit("TEST_DATABASE_URL vise une base remplie : refus de l'effacer", returncode=3)
    yield pool
    pool.close()


@pytest.fixture(autouse=True)
def schema(pool: Pool) -> None:
    with pool.connection() as conn:
        conn.execute(
            "drop table if exists public.legi_chunks, public.juri_chunks, public.legi_sync, "
            "public.index_meta, public.legi_migrations cascade"
        )
    assert migrate(pool, MIGRATIONS)


@pytest.fixture
def embedder() -> FakeEmbedder:
    return FakeEmbedder()


@pytest.fixture
def store(pool: Pool) -> PostgresIndexStore:
    return PostgresIndexStore(pool)


@pytest.fixture
def repository(pool: Pool) -> PostgresPassageRepository:
    return PostgresPassageRepository(pool)


@pytest.fixture
def pipeline(store: PostgresIndexStore, embedder: FakeEmbedder) -> IngestionPipeline:
    return IngestionPipeline(store, embedder)
