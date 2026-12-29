import datetime as dt
from pathlib import Path

import httpx
import pytest

from builders import CIVIL, FakeEmbedder, article_path, article_xml, decision_xml, make_archive
from legi_rag.adapters.postgres import (
    EmbeddingModelMismatchError,
    Pool,
    PostgresIndexStore,
    PostgresPassageRepository,
    migrate,
)
from legi_rag.domain.models import Fund
from legi_rag.ingestion.dila import DilaClient
from legi_rag.ingestion.pipeline import IngestionPipeline, SyncService
from legi_rag.ingestion.scope import Scope

from .conftest import MIGRATIONS

GLOBAL = "Freemium_legi_global_20261201-120000.tar.gz"
INCREMENT = "LEGI_20261202-210000.tar.gz"
A, B, C, D = (f"LEGIARTI00000000000{i}" for i in range(1, 5))


def article_ids(pool: Pool) -> list[str]:
    with pool.connection() as conn:
        return [r[0] for r in conn.execute("select distinct article_id from public.legi_chunks order by 1")]


@pytest.fixture
def global_archive(tmp_path: Path) -> Path:
    return make_archive(
        tmp_path / GLOBAL,
        {
            article_path(A): article_xml(A, "L1234-1", "Le salarié licencié a droit à un préavis."),
            article_path(B): article_xml(B, "L5221-2", "Le préfet délivre l'autorisation de travail."),
            article_path(C): article_xml(C, "L9999-9", "Règle abrogée.", state="ABROGE"),
            article_path(D, in_force=False): article_xml(D, "L8888-8", "Hors vigueur."),
        },
    )


def test_new_version_replaces_the_old_one_and_deletions_apply(
    pool: Pool, pipeline: IngestionPipeline, global_archive: Path, tmp_path: Path
) -> None:
    report = pipeline.apply(global_archive, Fund.LEGI, Scope())
    assert (report.upserted, article_ids(pool)) == (2, [A, B])

    increment = make_archive(
        tmp_path / INCREMENT,
        {
            article_path(A): article_xml(A, "L1234-1", "Ancienne version.", state="MODIFIE"),
            article_path(D): article_xml(D, "L1234-1", "Le préavis est d'un mois.", start="2026-12-02"),
            "20261202-210000/liste_suppression_legi.dat": f"legi/global/{B}\n".encode(),
        },
    )
    report = pipeline.apply(increment, Fund.LEGI, Scope())
    assert (report.upserted, report.deleted, article_ids(pool)) == (1, 2, [D])
    assert pipeline.apply(increment, Fund.LEGI, Scope()).skipped


def test_unchanged_text_is_not_embedded_again(
    pipeline: IngestionPipeline, embedder: FakeEmbedder, global_archive: Path
) -> None:
    pipeline.apply(global_archive, Fund.LEGI, Scope())
    count = len(embedder.embedded)
    report = pipeline.apply(global_archive, Fund.LEGI, Scope(), force=True)
    assert (report.upserted, report.embedded_chunks) == (2, 0)
    assert len(embedder.embedded) == count


def test_new_global_archive_removes_what_it_no_longer_contains(
    pool: Pool, pipeline: IngestionPipeline, global_archive: Path, tmp_path: Path
) -> None:
    pipeline.apply(global_archive, Fund.LEGI, Scope())
    newer = make_archive(
        tmp_path / "Freemium_legi_global_20270101-120000.tar.gz",
        {article_path(A): article_xml(A, "L1234-1", "Le salarié licencié a droit à un préavis.")},
    )
    assert pipeline.apply(newer, Fund.LEGI, Scope()).deleted == 1
    assert article_ids(pool) == [A]


def test_shortened_document_loses_its_extra_chunks(
    pool: Pool, pipeline: IngestionPipeline, tmp_path: Path
) -> None:
    for name, content in (("LEGI_20261202-210000", "mot " * 3000), ("LEGI_20261203-210000", "Court.")):
        path = make_archive(tmp_path / f"{name}.tar.gz", {article_path(A): article_xml(A, "L1", content)})
        pipeline.apply(path, Fund.LEGI, Scope())
    with pool.connection() as conn:
        assert conn.execute("select id from public.legi_chunks").fetchall() == [(f"{A}#0",)]


def test_scope_limits_texts_and_decisions(pool: Pool, pipeline: IngestionPipeline, tmp_path: Path) -> None:
    laws = make_archive(
        tmp_path / GLOBAL,
        {
            article_path(A): article_xml(A, "L1", "Travail."),
            article_path(B, text_id=CIVIL): article_xml(B, "9", "Civil.", text_id=CIVIL),
        },
    )
    pipeline.apply(laws, Fund.LEGI, Scope(text_ids=frozenset({CIVIL})))
    assert article_ids(pool) == [B]

    paris, douai = "Cour d'appel de Paris", "Cour d'appel de Douai"
    rulings = make_archive(
        tmp_path / "CAPP_20261202-210000.tar.gz",
        {
            "juri/JURITEXT000000000001.xml": decision_xml(
                "JURITEXT000000000001", "1", "Motifs", jurisdiction=paris
            ),
            "juri/JURITEXT000000000002.xml": decision_xml(
                "JURITEXT000000000002", "2", "Motifs", jurisdiction=douai
            ),
            "juri/JURITEXT000000000003.xml": decision_xml(
                "JURITEXT000000000003", "3", "Motifs", jurisdiction=paris, date="1999-01-01"
            ),
        },
    )
    scope = Scope(jurisdictions=frozenset({paris}), decided_since=dt.date(2020, 1, 1))
    assert pipeline.apply(rulings, Fund.CAPP, scope).upserted == 1


def test_index_refuses_another_embedding_model(
    pipeline: IngestionPipeline,
    store: PostgresIndexStore,
    repository: PostgresPassageRepository,
    global_archive: Path,
) -> None:
    pipeline.apply(global_archive, Fund.LEGI, Scope())
    repository.check_embedding_model("fake")
    with pytest.raises(EmbeddingModelMismatchError, match="fake"):
        repository.check_embedding_model("autre")
    with pytest.raises(EmbeddingModelMismatchError):
        store.bind_embedding_model("autre")


def test_migrations_run_once(pool: Pool) -> None:
    assert migrate(pool, MIGRATIONS) == []


def test_sync_downloads_and_applies_what_is_missing(
    pool: Pool, store: PostgresIndexStore, pipeline: IngestionPipeline, global_archive: Path, tmp_path: Path
) -> None:
    increment = make_archive(
        tmp_path / INCREMENT, {article_path(D): article_xml(D, "L1", "Nouvel article.", start="2026-12-02")}
    )
    files = {p.name: p.read_bytes() for p in (global_archive, increment)}
    old = "LEGI_20261130-210000.tar.gz"  # antérieure à l'archive globale : ne doit pas être demandée

    def dila(request: httpx.Request) -> httpx.Response:
        name = request.url.path.rsplit("/", 1)[-1]
        if not name:
            return httpx.Response(200, text="".join(f'<a href="{n}">' for n in (*files, old)))
        return httpx.Response(200, stream=httpx.ByteStream(files[name]))

    downloads = tmp_path / "data"
    client = DilaClient(client=httpx.Client(transport=httpx.MockTransport(dila)))
    sync = SyncService(store, pipeline, client, downloads)
    with pytest.raises(RuntimeError, match="init"):
        sync.update(Fund.LEGI, Scope())
    assert [r.archive for r in sync.initialise(Fund.LEGI, Scope())] == [GLOBAL, INCREMENT]
    assert article_ids(pool) == [A, B, D]
    assert sync.update(Fund.LEGI, Scope()) == []
    assert list(downloads.iterdir()) == []
