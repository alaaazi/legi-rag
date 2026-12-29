"""Avec la vraie bibliothèque Langfuse et un serveur local : que part-il réellement sur le réseau ?"""

import gzip
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from legi_rag.adapters.tracing import create_tracer
from legi_rag.config import Settings

pytest.importorskip("langfuse")


@pytest.fixture
def collector() -> Iterator[tuple[str, list[bytes]]]:
    received: list[bytes] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            received.append(gzip.decompress(body) if self.headers.get("Content-Encoding") == "gzip" else body)
            self.send_response(200)
            self.end_headers()

        def log_message(self, *args: object) -> None:
            return None

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", received
    server.shutdown()


def test_question_and_answer_stay_out_of_the_traces(collector: tuple[str, list[bytes]]) -> None:
    url, received = collector
    settings = Settings(
        _env_file=None,
        DATABASE_URL="postgresql://localhost/x",
        langfuse_public_key="pk-test",
        langfuse_secret_key="sk-test",
        LANGFUSE_BASE_URL=url,
    )
    tracer = create_tracer(settings)
    with tracer.span("question", input="Affaire confidentielle Dupont") as root:
        with tracer.span("rediger", model="mistral-small") as span:
            span.update(usage={"input": 10, "output": 5}, output="Dupont doit payer")
        root.update(output="Dupont doit payer", status="repondu")
    tracer.flush()
    sent = b"".join(received)
    assert b"rediger" in sent
    assert b"mistral-small" in sent
    assert b"Dupont" not in sent
