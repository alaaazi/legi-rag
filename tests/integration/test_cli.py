import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from builders import FakeEmbedder, article_path, article_xml, make_archive
from legi_rag.adapters.postgres import Pool
from legi_rag.config import Settings
from legi_rag.container import Container
from legi_rag.interfaces import cli

runner = CliRunner()


@pytest.fixture(autouse=True)
def container(pool: Pool, embedder: FakeEmbedder, monkeypatch: pytest.MonkeyPatch) -> None:
    def build() -> Container:
        c = Container(Settings(_env_file=None, DATABASE_URL="postgresql://localhost/x"))
        c.__dict__.update(pool=pool, embedder=embedder)
        c.close = lambda: None  # type: ignore[method-assign]
        return c

    monkeypatch.setattr(cli, "Container", build)


def test_apply_check_and_stats(tmp_path: Path) -> None:
    article = article_xml("LEGIARTI000000000001", "L1234-1", "Le salarié a droit à un préavis.")
    archive = make_archive(
        tmp_path / "LEGI_20261202-210000.tar.gz", {article_path("LEGIARTI000000000001"): article}
    )
    result = runner.invoke(cli.app, ["ingest", "apply", str(archive)])
    assert result.exit_code == 0, result.output
    assert "1 documents" in result.output
    assert "déjà appliquée" in runner.invoke(cli.app, ["ingest", "apply", str(archive)]).output

    draft = tmp_path / "projet.txt"
    draft.write_text("Vu l'article L. 1234-1 du code du travail", encoding="utf-8")
    assert runner.invoke(cli.app, ["verifier", str(draft)]).exit_code == 0
    draft.write_text("Vu l'article L. 4242-4 du code du travail", encoding="utf-8")
    result = runner.invoke(cli.app, ["verifier", str(draft)])
    assert (result.exit_code, "À VÉRIFIER" in result.output) == (2, True)

    stats = json.loads(runner.invoke(cli.app, ["stats"]).output)
    assert stats["textes"] == [{"texte": "Code du travail", "articles": 1, "extraits": 1}]
    assert stats["modele_embedding"] == "fake"


def test_expected_errors_are_short(tmp_path: Path) -> None:
    fake = tmp_path / "faux.docx"
    fake.write_bytes(b"pas un zip")
    result = runner.invoke(cli.app, ["verifier", str(fake)])
    assert result.exit_code == 1
    assert "n'est pas un document Word" in result.output
    assert "Traceback" not in result.output
