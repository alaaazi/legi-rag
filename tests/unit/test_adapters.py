import io
import json
import time
import tracemalloc
import zipfile
from collections.abc import Callable, Iterator
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from pydantic import ValidationError

from legi_rag.adapters import http
from legi_rag.adapters.embeddings import GeminiEmbedder
from legi_rag.adapters.llm import ClaudeModel, GeminiModel, LocalModel, create_language_model
from legi_rag.adapters.local_embeddings import BgeM3Embedder, group_by_length
from legi_rag.adapters.tracing import LangfuseTracer, NullTracer, create_tracer
from legi_rag.config import Settings
from legi_rag.domain.models import Fund
from legi_rag.domain.ports import ProviderError
from legi_rag.drafting.docx import UnreadableDocumentError, read_docx
from legi_rag.ingestion.dila import Archive, DilaClient, parse_archive_name


def client(handler: Callable[[httpx.Request], httpx.Response]) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def settings(**values: Any) -> Settings:
    return Settings(_env_file=None, **{"DATABASE_URL": "postgresql://u:p@localhost/x", **values})


# --- modèles de langage : une réponse coupée n'est jamais rendue ------------------------------------------


def claude(stop_reason: str, text: str = "Un mois [1].") -> ClaudeModel:
    message = SimpleNamespace(
        content=[SimpleNamespace(type="text", text=text)],
        stop_reason=stop_reason,
        usage=SimpleNamespace(input_tokens=10, output_tokens=5),
    )
    return ClaudeModel("claude", client=SimpleNamespace(messages=SimpleNamespace(create=lambda **_: message)))


def gemini(reason: str) -> GeminiModel:
    parts = [{"text": "réflexion", "thought": True}, {"text": "Un mois [1]."}]
    usage = {"promptTokenCount": 10, "candidatesTokenCount": 5, "thoughtsTokenCount": 20}
    body = {"candidates": [{"finishReason": reason, "content": {"parts": parts}}], "usageMetadata": usage}
    return GeminiModel("gemini", "clé", client(lambda _: httpx.Response(200, json=body)))


def local(reason: str) -> LocalModel:
    body = {"choices": [{"finish_reason": reason, "message": {"content": "Un mois [1]."}}]}
    return LocalModel("mistral", "http://localhost:11434/v1", client(lambda _: httpx.Response(200, json=body)))


@pytest.mark.parametrize("model", [claude("end_turn"), gemini("STOP"), local("stop")])
def test_complete_answer(model: Any) -> None:
    assert model.complete("s", "u").text == "Un mois [1]."


@pytest.mark.parametrize("model", [claude("max_tokens"), claude("refusal"), gemini("MAX_TOKENS"), local("length")])
def test_truncated_answer_is_refused(model: Any) -> None:
    with pytest.raises(ProviderError, match="incomplète"):
        model.complete("s", "u")


def test_gemini_reasoning_tokens_are_counted_as_output() -> None:
    assert gemini("STOP").complete("s", "u").usage == {"input": 10, "output": 25}


@pytest.mark.parametrize(("quick", "sent"), [(True, {"thinkingLevel": "low"}), (False, None)])
def test_a_quick_task_asks_gemini_to_think_less(
    quick: bool, sent: dict[str, str] | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    bodies: list[dict[str, Any]] = []

    def post(_client: Any, _url: str, body: dict[str, Any], **_: Any) -> dict[str, Any]:
        bodies.append(body)
        return {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "{}"}]}}]}

    monkeypatch.setattr("legi_rag.adapters.llm.post_json", post)
    create_language_model(settings(gemini_api_key="test"), "gemini", quick=quick).complete("s", "u")
    assert bodies[0]["generationConfig"].get("thinkingConfig") == sent


# --- embeddings ------------------------------------------------------------------------------------------


def test_embeddings_keep_the_order_of_the_texts() -> None:
    def embed(request: httpx.Request) -> httpx.Response:
        texts = [r["content"]["parts"][0]["text"] for r in json.loads(request.content)["requests"]]
        return httpx.Response(200, json={"embeddings": [{"values": [float(t.split()[-1])] * 1024} for t in texts]})

    vectors = GeminiEmbedder("clé", client(embed)).embed_documents([str(i) for i in range(230)])
    assert [v[0] for v in vectors] == list(range(230))


def test_local_batches_respect_the_token_budget_and_cover_every_text() -> None:
    lengths = [900, 10, 500, 12, 1500, 480, 11]
    batches = list(group_by_length(lengths, 1000))
    assert sorted(i for b in batches for i in b) == list(range(len(lengths)))
    assert all(len(b) == 1 or max(lengths[i] for i in b) * len(b) <= 1000 for b in batches)


def test_missing_local_model_file_is_explained(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match=r"tokenizer\.json"):
        BgeM3Embedder(model_dir=tmp_path)


def test_incomplete_embeddings_are_refused() -> None:
    embedder = GeminiEmbedder("clé", client(lambda _: httpx.Response(200, json={"embeddings": []})))
    with pytest.raises(ProviderError):
        embedder.embed_query("question")


# --- HTTP ------------------------------------------------------------------------------------------------


def test_retries_then_succeeds(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(http.time, "sleep", lambda _: None)
    codes = iter([429, 503, 200])
    assert http.post_json(
        client(lambda _: httpx.Response(next(codes), json={"ok": 1})), "http://x", {}, provider="p"
    ) == {"ok": 1}


def test_client_error_is_not_retried() -> None:
    calls: list[int] = []

    def refuse(_: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(400, text="mauvaise requête")

    with pytest.raises(ProviderError, match="HTTP 400"):
        http.post_json(client(refuse), "http://x", {}, provider="p")
    assert len(calls) == 1


def test_provider_message_is_not_copied_into_the_error() -> None:
    body = {"error": {"status": "INVALID_ARGUMENT", "message": "contenu refusé : question privée"}}
    with pytest.raises(ProviderError) as caught:
        http.post_json(client(lambda _: httpx.Response(400, json=body)), "http://x", {}, provider="p")
    assert str(caught.value) == "p : HTTP 400 INVALID_ARGUMENT"


def test_gives_up_after_the_deadline() -> None:
    with pytest.raises(ProviderError, match="HTTP 503"):
        http.post_json(client(lambda _: httpx.Response(503)), "http://x", {}, provider="p", deadline=0)


# --- DILA ------------------------------------------------------------------------------------------------


def test_archive_names() -> None:
    assert parse_archive_name("Freemium_capp_global_20261108-140000.tar.gz") == Archive(
        "Freemium_capp_global_20261108-140000.tar.gz", Fund.CAPP, "20261108-140000", True
    )
    assert parse_archive_name("LEGI_20261211-214211.tar.gz") is not None
    assert parse_archive_name("JADE_20261211-214211.tar.gz") is None
    assert parse_archive_name("autre.tar.gz") is None


@pytest.mark.parametrize("response", [httpx.Response(503), httpx.Response(200, text="<h1>Maintenance</h1>")])
def test_outage_is_not_mistaken_for_no_news(response: httpx.Response) -> None:
    with pytest.raises(ProviderError):
        DilaClient(client=client(lambda _: response)).list_archives(Fund.LEGI)


ARCHIVE = Archive("LEGI_20261211-214211.tar.gz", Fund.LEGI, "20261211-214211", False)


class CutStream(httpx.SyncByteStream):
    def __init__(self, data: bytes) -> None:
        self._data = data

    def __iter__(self) -> Iterator[bytes]:
        yield self._data
        raise httpx.RemoteProtocolError("coupure")


@pytest.mark.parametrize("server_resumes", [True, False])
def test_download_resumes_after_a_cut(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, server_resumes: bool
) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    content, asked = b"0123456789", []

    def server(request: httpx.Request) -> httpx.Response:
        asked.append(request.headers.get("range"))
        start = int(asked[-1][6:-1]) if asked[-1] and server_resumes else 0
        status = 206 if start else 200
        if len(asked) < 3:
            return httpx.Response(status, stream=CutStream(content[start : start + 4]))
        return httpx.Response(status, stream=httpx.ByteStream(content[start:]))

    path = DilaClient(client=client(server)).download(ARCHIVE, tmp_path)
    assert path.read_bytes() == content
    assert asked[:2] == [None, "bytes=4-"]


def test_leftover_that_no_longer_matches_is_restarted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    (tmp_path / f"{ARCHIVE.name}.part").write_bytes(b"trop long")
    dila = DilaClient(
        client=client(
            lambda r: (
                httpx.Response(416)
                if "range" in r.headers
                else httpx.Response(200, stream=httpx.ByteStream(b"ok"))
            )
        )
    )
    assert dila.download(ARCHIVE, tmp_path).read_bytes() == b"ok"


@pytest.mark.parametrize(("status", "tries"), [(404, 1), (500, 6)])
def test_interrupted_download_leaves_no_archive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, status: int, tries: int
) -> None:
    monkeypatch.setattr("time.sleep", lambda _: None)
    calls = []
    with pytest.raises(ProviderError):
        DilaClient(client=client(lambda r: calls.append(r) or httpx.Response(status))).download(ARCHIVE, tmp_path)
    assert len(calls) == tries
    assert not (tmp_path / ARCHIVE.name).exists()


# --- configuration --------------------------------------------------------------------------------------


def test_production_requires_an_api_key() -> None:
    with pytest.raises(ValidationError, match="API_KEY"):
        settings(environment="production")


def test_tls_is_required_for_remote_databases() -> None:
    assert settings().database_connect_args == {}
    assert settings(DATABASE_URL="postgresql://u:p@db.example.com/x").database_connect_args == {
        "sslmode": "require"
    }
    strict = settings(DATABASE_URL="postgresql://u:p@db.example.com/x", database_ca_cert="ca.pem")
    assert strict.database_connect_args["sslmode"] == "verify-full"


def test_secrets_are_not_printed() -> None:
    assert "motdepasse" not in repr(settings(DATABASE_URL="postgresql://u:motdepasse@localhost/x"))


# --- observabilité -------------------------------------------------------------------------------------


class RecordingLangfuse:
    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    def start_as_current_observation(self, **fields: Any) -> Any:
        self.sent.append(fields)
        return nullcontext(SimpleNamespace(update=lambda **kw: self.sent.append(kw)))


@pytest.mark.parametrize(("capture", "visible"), [(False, False), (True, True)])
def test_content_is_traced_only_on_request(capture: bool, visible: bool) -> None:
    recorder = RecordingLangfuse()
    with LangfuseTracer(recorder, capture_content=capture).span("question", input="Question privée") as span:
        span.update(output="Réponse privée", status="repondu")
    sent = json.dumps(recorder.sent, ensure_ascii=False)
    assert ("privée" in sent) is visible
    assert "repondu" in sent


def test_tracing_is_off_without_keys() -> None:
    assert isinstance(create_tracer(settings()), NullTracer)


# --- Word ----------------------------------------------------------------------------------------------


def docx(body: str) -> io.BytesIO:
    main = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    compatibility = "http://schemas.openxmlformats.org/markup-compatibility/2006"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        xml = f'<w:document xmlns:w="{main}" xmlns:mc="{compatibility}"><w:body>{body}</w:body></w:document>'
        archive.writestr("word/document.xml", xml)
    buffer.seek(0)
    return buffer


def test_docx_reads_split_runs_and_ignores_deleted_text(tmp_path: Path) -> None:
    path = tmp_path / "projet.docx"
    path.write_bytes(
        docx(
            "<w:p><w:r><w:t>Vu l'article L. 1234</w:t></w:r><w:r><w:noBreakHyphen/></w:r>"
            "<w:r><w:t>1</w:t></w:r><w:del><w:r><w:delText>supprimé</w:delText></w:r></w:del></w:p>"
            "<w:p><w:r><w:t>du code du travail</w:t></w:r></w:p>"
        ).getvalue()
    )
    assert read_docx(path) == "Vu l'article L. 1234-1\ndu code du travail"


def test_docx_text_box_is_read_once() -> None:
    box = "<w:p><w:r><w:t>zone</w:t></w:r></w:p>"
    content = (
        f"<mc:AlternateContent><mc:Choice>{box}</mc:Choice><mc:Fallback>{box}</mc:Fallback></mc:AlternateContent>"
    )
    text = read_docx(docx(f"<w:p><w:r><w:t>avant </w:t>{content}<w:t>après</w:t></w:r></w:p>"))
    assert text == "zone\navant après"


@pytest.mark.parametrize(
    "body",
    [
        pytest.param("<w:p><w:t>x</w:t>" * 5_000 + "</w:p>" * 5_000, id="paragraphes imbriqués"),
        pytest.param("<w:p/>" * 1_000_000, id="un million de paragraphes"),
        pytest.param("<w:p><w:t>" + "x" * 31_000_000 + "</w:t></w:p>", id="très compressé"),
        pytest.param("<w:p>", id="XML coupé"),
    ],
)
def test_trapped_docx_is_refused_quickly(body: str) -> None:
    document = docx(body)
    started = time.monotonic()
    with pytest.raises(UnreadableDocumentError):
        read_docx(document)
    assert time.monotonic() - started < 15  # temps linéaire : large marge pour une machine chargée


def test_forged_size_does_not_bypass_the_limit() -> None:
    size = 200_000_000
    forged = docx("x" * size).getvalue()
    real = zipfile.ZipFile(io.BytesIO(forged)).getinfo("word/document.xml").file_size
    forged = forged.replace(real.to_bytes(4, "little"), (1000).to_bytes(4, "little"))
    tracemalloc.start()
    try:
        with pytest.raises(UnreadableDocumentError):
            read_docx(io.BytesIO(forged))
        assert tracemalloc.get_traced_memory()[1] < 70_000_000
    finally:
        tracemalloc.stop()


def test_other_files_are_refused(tmp_path: Path) -> None:
    path = tmp_path / "faux.docx"
    path.write_bytes(b"pas un zip")
    with pytest.raises(UnreadableDocumentError):
        read_docx(path)
