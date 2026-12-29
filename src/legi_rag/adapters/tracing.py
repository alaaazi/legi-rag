"""Traces des réponses. Inactives par défaut ; vers Langfuse (à héberger soi-même) si des clés sont fournies.

Le contenu des questions et des réponses n'est envoyé que si LANGFUSE_CAPTURE_CONTENT=true.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from legi_rag.config import Settings
from legi_rag.domain.ports import Span, Tracer

_KINDS = {"rechercher": "retriever", "trier": "generation", "rediger": "generation", "controler": "guardrail"}


class _NullSpan:
    def update(self, **attributes: Any) -> None:
        return None


class NullTracer:
    @contextmanager
    def span(self, name: str, **attributes: Any) -> Iterator[Span]:
        yield _NullSpan()

    def flush(self) -> None:
        return None


class _LangfuseSpan:
    def __init__(self, observation: Any, capture_content: bool) -> None:
        self._observation = observation
        self._capture_content = capture_content

    def update(self, **attributes: Any) -> None:
        self._observation.update(**translate(attributes, self._capture_content))


def translate(attributes: dict[str, Any], capture_content: bool) -> dict[str, Any]:
    """Range les attributs dans les champs de Langfuse, sans le contenu sauf accord explicite."""
    fields: dict[str, Any] = {}
    metadata: dict[str, Any] = {}
    for key, value in attributes.items():
        if key in ("input", "output"):
            if capture_content:
                fields[key] = value
            else:
                metadata[f"{key}_caracteres"] = len(str(value))
        elif key == "usage":
            fields["usage_details"] = value
        elif key == "model":
            fields["model"] = value
        else:
            metadata[key] = value
    if metadata:
        fields["metadata"] = metadata
    return fields


class LangfuseTracer:
    def __init__(self, client: Any, *, capture_content: bool = False) -> None:
        self._client = client
        self._capture_content = capture_content

    @contextmanager
    def span(self, name: str, **attributes: Any) -> Iterator[Span]:
        fields = translate(attributes, self._capture_content)
        kind = _KINDS.get(name, "span")
        with self._client.start_as_current_observation(name=name, as_type=kind, **fields) as observation:
            yield _LangfuseSpan(observation, self._capture_content)

    def flush(self) -> None:
        self._client.flush()


def create_tracer(settings: Settings) -> Tracer:
    if settings.langfuse_public_key is None or settings.langfuse_secret_key is None:
        return NullTracer()
    from langfuse import Langfuse

    client = Langfuse(
        public_key=settings.langfuse_public_key.get_secret_value(),
        secret_key=settings.langfuse_secret_key.get_secret_value(),
        base_url=settings.langfuse_base_url,
        environment=settings.environment,
    )
    return LangfuseTracer(client, capture_content=settings.langfuse_capture_content)
