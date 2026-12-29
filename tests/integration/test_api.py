import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from builders import FakeEmbedder, ScriptedModel, article_path, article_xml, make_archive
from legi_rag.adapters.postgres import Pool
from legi_rag.adapters.tracing import NullTracer
from legi_rag.assistant.graph import LegalAssistant
from legi_rag.config import Settings
from legi_rag.container import Container
from legi_rag.domain.models import Fund
from legi_rag.domain.ports import Completion, ProviderError
from legi_rag.ingestion.pipeline import IngestionPipeline
from legi_rag.ingestion.scope import Scope
from legi_rag.interfaces.api import MAX_DOCUMENT_BYTES, WEB, create_app

KEY = {"X-API-Key": "secret"}
built = pytest.mark.skipif(not (WEB / "index.html").exists(), reason="page non compilée : npm run build")


class DownModel(ScriptedModel):
    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        raise ProviderError("clé interne à ne pas montrer")


@pytest.fixture
def container(pool: Pool, embedder: FakeEmbedder, pipeline: IngestionPipeline, tmp_path: Path) -> Container:
    article = article_xml("LEGIARTI000000000001", "L1234-1", "Le salarié a droit à un préavis d'un mois.")
    archive = make_archive(
        tmp_path / "LEGI_20261202-210000.tar.gz", {article_path("LEGIARTI000000000001"): article}
    )
    pipeline.apply(archive, Fund.LEGI, Scope())
    container = Container(Settings(_env_file=None, DATABASE_URL="postgresql://localhost/x", api_key="secret"))
    container.__dict__.update(pool=pool, embedder=embedder, tracer=NullTracer())
    model = ScriptedModel('{"pertinentes": [1]}', "Un mois [1].")
    container.__dict__["assistant"] = LegalAssistant(container.retriever, model, NullTracer())
    container.close = lambda: None  # type: ignore[method-assign]  # le pool est partagé entre les tests
    return container


@pytest.fixture
def api(container: Container) -> Iterator[TestClient]:
    with TestClient(create_app(container)) as client:
        yield client


@pytest.mark.parametrize("path", ["/ask", "/search", "/references/verifier", "/documents/texte"])
@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "faux"}, {"X-API-Key": "é"}])
def test_key_is_required(api: TestClient, path: str, headers: dict[str, str]) -> None:
    encoded = {k: v.encode("latin-1") for k, v in headers.items()}
    assert api.post(path, json={"question": "Quel préavis ?", "texte": "x"}, headers=encoded).status_code == 401


def test_ask_keeps_the_contract_used_by_the_app(api: TestClient) -> None:
    body = api.post("/ask", json={"question": "Quel préavis ?"}, headers=KEY).json()
    assert body["answer"] == "Un mois [1]."
    assert body["statut"] == "repondu"
    [source] = body["sources"]
    assert (source["n"], source["texte"], source["article"]) == (1, "Code du travail", "L1234-1")
    assert source["url"].startswith("https://www.legifrance.gouv.fr/")


def test_second_model_answers_only_when_it_is_set_and_asked(api: TestClient, container: Container) -> None:
    question = {"question": "Quel préavis ?", "comparaison": True}
    assert api.post("/ask", json=question, headers=KEY).status_code == 422
    assert [m["externe"] for m in api.get("/modeles", headers=KEY).json()] == [True]

    model = ScriptedModel('{"pertinentes": [1]}', "Le préavis est d'un mois [1].")
    container.settings.llm_compare = "local"
    container.__dict__["comparison_assistant"] = LegalAssistant(container.retriever, model, NullTracer())
    assert api.post("/ask", json={"question": "Quel préavis ?"}, headers=KEY).json()["answer"] == "Un mois [1]."
    assert "Le préavis" in api.post("/ask", json=question, headers=KEY).json()["answer"]
    assert [m["externe"] for m in api.get("/modeles", headers=KEY).json()] == [True, False]
    assert api.get("/modeles").status_code == 401


def test_search(api: TestClient) -> None:
    body = api.post("/search", json={"question": "préavis", "k": 3}, headers=KEY).json()
    assert body["resultats"][0]["article"] == "L1234-1"


def test_reference_check(api: TestClient) -> None:
    body = {"texte": "Vu les articles L. 1234-1 et L. 4242-4 du code du travail"}
    results = api.post("/references/verifier", json=body, headers=KEY).json()
    assert [(r["statut"], r["a_verifier"]) for r in results] == [("en_vigueur", False), ("introuvable", True)]


@pytest.mark.parametrize(
    "body", [{"question": "a"}, {"question": "x" * 2001}, {"question": "Quel préavis ?", "k": 99}]
)
def test_input_limits(api: TestClient, body: dict[str, object]) -> None:
    assert api.post("/ask", json=body, headers=KEY).status_code == 422


def test_provider_outage_gives_503_without_details(api: TestClient, container: Container) -> None:
    container.__dict__["assistant"] = LegalAssistant(container.retriever, DownModel(), NullTracer())
    response = api.post("/ask", json={"question": "Quel préavis ?"}, headers=KEY)
    assert response.status_code == 503
    assert "clé interne" not in response.text


def test_probes_are_public(api: TestClient) -> None:
    assert api.get("/health").json() == {"ok": True}
    assert api.get("/ready").json() == {"ok": True}


def test_word_document_is_read_then_checked(api: TestClient) -> None:
    document = (WEB / "projet-fictif.docx").read_bytes()
    text = api.post("/documents/texte", content=document, headers=KEY).json()["texte"]
    assert "Vu les articles 1103" in text
    results = api.post("/references/verifier", json={"texte": text}, headers=KEY).json()
    assert any(r["reference"].startswith("article L1235-99") for r in results)


@pytest.mark.parametrize(
    ("content", "status"), [(b"pas un document", 422), (b"", 422), (b"0" * (MAX_DOCUMENT_BYTES + 1), 413)]
)
def test_bad_document_is_refused(api: TestClient, content: bytes, status: int) -> None:
    assert api.post("/documents/texte", content=content, headers=KEY).status_code == status


@built
def test_web_page_loads_nothing_from_outside(api: TestClient) -> None:
    page = api.get("/")
    assert "default-src 'none'" in page.headers["content-security-policy"]
    files = re.findall(r'(?:src|href)="([^"]+)"', page.text)
    assert {Path(f).suffix for f in files} >= {".js", ".css"}
    for path in files:
        assert path.startswith("/web/")
        assert api.get(path).status_code == 200
    styles = "".join(css.read_text(encoding="utf-8") for css in WEB.rglob("*.css"))
    assert not re.search(r"url\([\"']?(?!/web/)", styles)


def test_missing_web_page_says_how_to_build_it(api: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("legi_rag.interfaces.api.WEB", Path("absent"))
    reply = api.get("/")
    assert reply.status_code == 503
    assert "npm run build" in reply.json()["detail"]


@built
def test_evaluation_page_shows_every_answer_with_official_links(api: TestClient) -> None:
    data = api.get("/web/evaluation.json").json()
    assert data["cas"]
    for case in data["cas"]:
        assert len(case["reponses"]) == len(data["modeles"])
        sources = case["documents"] + [s for r in case["reponses"] for s in r["sources"]]
        assert all(s["url"].startswith("https://www.legifrance.gouv.fr/") for s in sources)
        assert {r["verdict"] for r in case["reponses"]} <= {"juste", "incomplete", "fausse", "sans_reponse"}
