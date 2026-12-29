"""Assemblage des composants. Le seul endroit qui choisit les implémentations concrètes."""

from __future__ import annotations

from functools import cached_property

from .adapters.embeddings import create_embedder
from .adapters.llm import create_language_model
from .adapters.postgres import Pool, PostgresIndexStore, PostgresPassageRepository, create_pool
from .adapters.tracing import create_tracer
from .assistant.graph import LegalAssistant
from .config import Settings, get_settings
from .domain.ports import Embedder, Tracer
from .drafting.reference_check import ReferenceChecker
from .ingestion.dila import DilaClient
from .ingestion.pipeline import IngestionPipeline, SyncService
from .retrieval.rewriting import QuestionRewriter
from .retrieval.service import Retriever


class Container:
    """Chaque composant est créé à sa première utilisation, puis réutilisé."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    @cached_property
    def pool(self) -> Pool:
        return create_pool(self.settings)

    @cached_property
    def embedder(self) -> Embedder:
        return create_embedder(self.settings)

    @cached_property
    def repository(self) -> PostgresPassageRepository:
        return PostgresPassageRepository(self.pool)

    @cached_property
    def index(self) -> PostgresIndexStore:
        return PostgresIndexStore(self.pool)

    @cached_property
    def tracer(self) -> Tracer:
        return create_tracer(self.settings)

    @cached_property
    def retriever(self) -> Retriever:
        self.repository.check_embedding_model(self.embedder.name)
        return Retriever(self.repository, self.embedder, self.rewriter)

    @cached_property
    def rewriter(self) -> QuestionRewriter | None:
        provider = self.settings.query_rewriter
        return QuestionRewriter(create_language_model(self.settings, provider, quick=True)) if provider else None

    @cached_property
    def assistant(self) -> LegalAssistant:
        return LegalAssistant(self.retriever, create_language_model(self.settings), self.tracer)

    @cached_property
    def comparison_assistant(self) -> LegalAssistant | None:
        """Même recherche, mêmes contrôles, autre modèle. None si LLM_COMPARE n'est pas réglé."""
        other = self.settings.llm_compare
        if other is None or other == self.settings.llm:
            return None
        return LegalAssistant(self.retriever, create_language_model(self.settings, other), self.tracer)

    @cached_property
    def reference_checker(self) -> ReferenceChecker:
        return ReferenceChecker(self.repository)

    @cached_property
    def pipeline(self) -> IngestionPipeline:
        return IngestionPipeline(self.index, self.embedder)

    @cached_property
    def sync(self) -> SyncService:
        return SyncService(self.index, self.pipeline, DilaClient(), self.settings.data_dir)

    def close(self) -> None:
        if "tracer" in self.__dict__:
            self.tracer.flush()
        if "pool" in self.__dict__:
            self.pool.close()
