"""API HTTP.

uvicorn --factory legi_rag.interfaces.api:create_app
"""

from __future__ import annotations

import datetime as dt
import hmac
import io
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Self

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from psycopg import OperationalError
from psycopg_pool import PoolTimeout
from pydantic import BaseModel, Field
from starlette.middleware.base import RequestResponseEndpoint

from legi_rag import __version__
from legi_rag.assistant.models import AnswerStatus, Audience
from legi_rag.container import Container
from legi_rag.domain.models import Passage, SourceKind
from legi_rag.domain.ports import ProviderError
from legi_rag.drafting.docx import MAX_TEXT_CHARS, UnreadableDocumentError, read_docx
from legi_rag.drafting.reference_check import ReferenceStatus

log = logging.getLogger(__name__)
_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

MAX_DOCUMENT_BYTES = 10_000_000
WEB = Path(__file__).parent / "web"  # produit par « npm run build » dans frontend/
WEB_HEADERS = {  # la page n'exécute que son propre code et ne parle qu'à cette API
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "img-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-cache",
}


class SearchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    k: int = Field(8, ge=1, le=20, description="Nombre d'articles")
    decisions: int = Field(4, ge=0, le=20, description="Nombre de décisions de justice")
    text_ids: list[str] | None = Field(None, max_length=100, description="Limiter à ces textes (LEGITEXT…)")
    juridiction: str | None = Field(None, max_length=200, examples=["Cour d'appel de Paris"])


class QuestionRequest(SearchRequest):
    profil: Audience = Audience.CITIZEN
    comparaison: bool = Field(False, description="Répondre avec le second modèle (LLM_COMPARE)")


class DraftRequest(BaseModel):
    texte: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)


class DocumentText(BaseModel):
    texte: str


class Source(BaseModel):
    n: int
    type: SourceKind
    texte: str
    article: str | None
    numero: str | None
    date: dt.date | None
    url: str
    id: str

    @classmethod
    def of(cls, number: int, passage: Passage) -> Self:
        is_article = passage.kind is SourceKind.ARTICLE
        return cls(
            n=number,
            type=passage.kind,
            texte=passage.title,
            article=passage.number if is_article else None,
            numero=None if is_article else passage.number,
            date=passage.date,
            url=passage.url,
            id=passage.document_id,
        )


class Extract(Source):
    extrait: str
    score: float


class SearchResponse(BaseModel):
    resultats: list[Extract]
    references_absentes: list[str]


class ModelInfo(BaseModel):
    nom: str
    externe: bool = Field(description="La question sort de l'infrastructure : recherche, rédaction ou suivi")


class AnswerResponse(BaseModel):
    modele: str
    statut: AnswerStatus
    answer: str
    sources: list[Source]
    references_absentes: list[str]


class ReferenceResult(BaseModel):
    reference: str
    statut: ReferenceStatus
    a_verifier: bool
    passage: str
    url: str | None
    detail: str | None
    extrait: str | None = Field(description="Début du texte actuel, à comparer avec l'usage fait dans le projet")


def _container(request: Request) -> Container:
    container: Container = request.app.state.container
    return container


Deps = Annotated[Container, Depends(_container)]


def _authenticate(container: Deps, key: Annotated[str | None, Depends(_api_key_header)]) -> None:
    expected = container.settings.api_key
    if expected is None:  # possible uniquement en développement : voir Settings
        return
    if key is None or not hmac.compare_digest(key.encode(), expected.get_secret_value().encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "clé API absente ou invalide")


def create_app(container: Container | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.container = container or Container()
        logging.basicConfig(level=app.state.container.settings.log_level)
        yield
        app.state.container.close()

    app = FastAPI(title="LégiRAG — droit français", version=__version__, lifespan=lifespan)
    protected = [Depends(_authenticate)]

    @app.exception_handler(ProviderError)
    async def provider_unavailable(_: Request, error: ProviderError) -> JSONResponse:
        log.error("fournisseur indisponible : %s", error)
        return JSONResponse({"detail": "service d'IA momentanément indisponible"}, 503)

    @app.exception_handler(OperationalError)
    @app.exception_handler(PoolTimeout)
    async def database_unavailable(_: Request, error: Exception) -> JSONResponse:
        log.error("base indisponible : %s", type(error).__name__)
        return JSONResponse({"detail": "base de données momentanément indisponible"}, 503)

    @app.post("/ask", dependencies=protected, summary="Réponse rédigée, sourcée et contrôlée")
    def ask(body: QuestionRequest, deps: Deps) -> AnswerResponse:
        assistant = deps.comparison_assistant if body.comparaison else deps.assistant
        if assistant is None:
            raise HTTPException(422, "aucun second modèle n'est réglé sur ce serveur (LLM_COMPARE)")
        answer = assistant.ask(
            body.question,
            audience=body.profil,
            articles=body.k,
            decisions=body.decisions,
            text_ids=body.text_ids,
            jurisdiction=body.juridiction,
        )
        return AnswerResponse(
            modele=assistant.model_name,
            statut=answer.status,
            answer=answer.text,
            sources=[Source.of(s.number, s.passage) for s in answer.sources],
            references_absentes=answer.missing_references,
        )

    @app.get("/modeles", dependencies=protected, summary="Modèle de rédaction, puis second modèle s'il existe")
    def models(deps: Deps) -> list[ModelInfo]:
        settings = deps.settings
        choices = [(settings.llm, deps.assistant), (settings.llm_compare, deps.comparison_assistant)]
        return [ModelInfo(nom=a.model_name, externe=settings.question_leaves(p)) for p, a in choices if p and a]

    @app.post("/search", dependencies=protected, summary="Extraits pertinents, sans rédaction")
    def search(body: SearchRequest, deps: Deps) -> SearchResponse:
        result = deps.retriever.retrieve(
            body.question,
            articles=body.k,
            decisions=body.decisions,
            text_ids=body.text_ids,
            jurisdiction=body.juridiction,
        )
        extracts = [
            Extract(**Source.of(n, p).model_dump(), extrait=p.content, score=p.score)
            for n, p in enumerate(result.passages, 1)
        ]
        return SearchResponse(resultats=extracts, references_absentes=result.missing_references)

    @app.post(
        "/references/verifier",
        dependencies=protected,
        summary="Contrôle des articles et pourvois visés dans un projet de décision, sans IA",
    )
    def check_references(body: DraftRequest, deps: Deps) -> list[ReferenceResult]:
        return [
            ReferenceResult(
                reference=r.reference,
                statut=r.status,
                a_verifier=r.needs_review,
                passage=r.found_in,
                url=r.url,
                detail=r.detail,
                extrait=r.excerpt,
            )
            for r in deps.reference_checker.check(body.texte)
        ]

    @app.post(
        "/documents/texte",
        dependencies=protected,
        summary="Texte d'un document Word, envoyé tel quel dans le corps de la requête ; rien n'est conservé",
    )
    async def document_text(request: Request) -> DocumentText:
        content = bytearray()
        async for part in request.stream():
            content += part
            if len(content) > MAX_DOCUMENT_BYTES:
                raise HTTPException(413, "document trop volumineux (10 Mo au plus)")
        try:
            text = await run_in_threadpool(read_docx, io.BytesIO(content))
        except UnreadableDocumentError as error:
            raise HTTPException(422, str(error)) from error
        return DocumentText(texte=text)

    @app.middleware("http")
    async def web_headers(request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/web/"):
            response.headers.update(WEB_HEADERS)
        return response

    @app.get("/", include_in_schema=False)
    def web_page() -> FileResponse:
        page = WEB / "index.html"
        if not page.exists():
            raise HTTPException(503, "page web absente : lancer « npm ci && npm run build » dans frontend/")
        return FileResponse(page)

    app.mount("/web", StaticFiles(directory=WEB, check_dir=False))

    @app.get("/health", summary="Le processus répond")
    def health() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/ready", summary="La base répond")
    def ready(deps: Deps) -> dict[str, bool]:
        with deps.pool.connection(timeout=3) as conn:
            conn.execute("select 1")
        return {"ok": True}

    return app
