"""Modèles d'embedding en ligne (1024 dimensions) et choix du modèle. Le modèle local a son propre module."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import httpx

from legi_rag.config import Settings
from legi_rag.domain.ports import EMBEDDING_DIM, Embedder, ProviderError, Vector

from .http import post_json
from .local_embeddings import BgeM3Embedder

_INDEXING_DEADLINE = 300.0  # l'indexation peut attendre un quota ; une question, non
_QUERY_DEADLINE = 15.0
_PARALLEL_BATCHES = 4


def _checked(vectors: list[Vector], expected: int, provider: str) -> list[Vector]:
    if len(vectors) != expected or any(len(v) != EMBEDDING_DIM for v in vectors):
        raise ProviderError(
            f"{provider} : {len(vectors)} vecteurs reçus pour {expected} textes, ou taille inattendue"
        )
    return vectors


def _in_batches(
    texts: Sequence[str], size: int, embed: Callable[[Sequence[str], float], list[Vector]]
) -> list[Vector]:
    """Quelques lots à la fois, résultat dans l'ordre des textes."""
    batches = [texts[i : i + size] for i in range(0, len(texts), size)]
    with ThreadPoolExecutor(_PARALLEL_BATCHES) as executor:
        results = executor.map(lambda batch: embed(batch, _INDEXING_DEADLINE), batches)
        return [vector for vectors in results for vector in vectors]


class OpenAICompatibleEmbedder:
    """Mistral et OpenAI partagent le même format de requête."""

    def __init__(self, name: str, url: str, model: str, api_key: str, extra: dict[str, Any], batch: int) -> None:
        self.name = name
        self._url, self._model, self._extra, self._batch = url, model, extra, batch
        self._client = httpx.Client(timeout=60, headers={"Authorization": f"Bearer {api_key}"})

    def _embed(self, texts: Sequence[str], deadline: float) -> list[Vector]:
        body = {"model": self._model, "input": list(texts), **self._extra}
        data = post_json(self._client, self._url, body, provider=self.name, deadline=deadline)["data"]
        ordered = sorted(data, key=lambda d: d["index"])
        return _checked([d["embedding"] for d in ordered], len(texts), self.name)

    def embed_documents(self, texts: Sequence[str]) -> list[Vector]:
        return _in_batches(texts, self._batch, self._embed)

    def embed_query(self, text: str) -> Vector:
        return self._embed([text], _QUERY_DEADLINE)[0]


class GeminiEmbedder:
    """gemini-embedding-2 : le rôle (question ou document) se donne par un préfixe dans le texte."""

    name = "gemini-embedding-2"
    _BATCH = 50

    def __init__(self, api_key: str, client: httpx.Client | None = None) -> None:
        self._url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.name}:batchEmbedContents"
        self._client = client or httpx.Client(timeout=60, headers={"x-goog-api-key": api_key})

    def _embed(self, texts: Sequence[str], deadline: float) -> list[Vector]:
        requests = [
            {
                "model": f"models/{self.name}",
                "content": {"parts": [{"text": text}]},
                "outputDimensionality": EMBEDDING_DIM,
            }
            for text in texts
        ]
        data = post_json(self._client, self._url, {"requests": requests}, provider=self.name, deadline=deadline)
        return _checked([e["values"] for e in data["embeddings"]], len(texts), self.name)

    def embed_documents(self, texts: Sequence[str]) -> list[Vector]:
        return _in_batches([f"title: none | text: {t}" for t in texts], self._BATCH, self._embed)

    def embed_query(self, text: str) -> Vector:
        return self._embed([f"task: search result | query: {text}"], _QUERY_DEADLINE)[0]


def create_embedder(settings: Settings) -> Embedder:
    match settings.embedder:
        case "bge-m3":
            return BgeM3Embedder(
                gpu=settings.embed_device == "gpu",
                gpu_index=settings.embed_gpu_index,
                model_dir=settings.embed_model_dir,
            )
        case "gemini":
            return GeminiEmbedder(settings.require("gemini_api_key"))
        case "mistral":
            return OpenAICompatibleEmbedder(
                "mistral-embed",
                "https://api.mistral.ai/v1/embeddings",
                "mistral-embed",
                settings.require("mistral_api_key"),
                extra={},
                batch=32,
            )
        case "openai":
            return OpenAICompatibleEmbedder(
                "openai-3-small-1024",
                "https://api.openai.com/v1/embeddings",
                "text-embedding-3-small",
                settings.require("openai_api_key"),
                extra={"dimensions": EMBEDDING_DIM},
                batch=64,
            )
