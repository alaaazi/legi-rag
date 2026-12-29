"""Contrats entre le métier et l'extérieur. Les adaptateurs les implémentent, les tests les simulent."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from typing import Any, Protocol

from .models import Fund, Passage

EMBEDDING_DIM = 1024
Vector = list[float]


class ProviderError(RuntimeError):
    """Un service externe (LLM, embeddings, DILA) n'a pas rendu un résultat exploitable."""


class Embedder(Protocol):
    @property
    def name(self) -> str: ...
    def embed_documents(self, texts: Sequence[str]) -> list[Vector]: ...
    def embed_query(self, text: str) -> Vector: ...


@dataclass(frozen=True, slots=True)
class Completion:
    text: str
    model: str
    usage: dict[str, int] = field(default_factory=dict)


class LanguageModel(Protocol):
    @property
    def name(self) -> str: ...
    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        """Rend une réponse complète, ou lève ProviderError. Une réponse coupée n'est jamais rendue."""
        ...


@dataclass(frozen=True, slots=True)
class ArticleMatch:
    """Un article trouvé par son numéro exact."""

    passage: Passage
    in_force: bool
    end_date: str | None


class PassageRepository(Protocol):
    def find_articles(
        self, key: str, text_id: str | None, *, limit: int = 3, include_future: bool = False
    ) -> list[ArticleMatch]: ...
    def cited_articles(self, references: Sequence[tuple[str, str]]) -> dict[tuple[str, str], Passage]:
        """Articles en vigueur, par couple (numéro normalisé, identifiant du texte)."""

    def search_articles(
        self, query: str, vector: Vector | None, k: int, text_ids: Sequence[str] | None = None
    ) -> list[Passage]: ...
    def search_decisions(
        self, query: str, vector: Vector | None, k: int, jurisdiction: str | None = None
    ) -> list[Passage]: ...
    def find_decision(self, case_number: str) -> Passage | None: ...
    def indexed_text_ids(self) -> set[str]: ...
    def indexed_funds(self) -> set[Fund]: ...


class Span(Protocol):
    def update(self, **attributes: Any) -> None: ...


class Tracer(Protocol):
    def span(self, name: str, **attributes: Any) -> AbstractContextManager[Span]: ...
    def flush(self) -> None: ...
