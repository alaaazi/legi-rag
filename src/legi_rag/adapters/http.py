"""Appels HTTP aux fournisseurs d'IA : reprises bornées, erreurs explicites."""

from __future__ import annotations

import re
import time
from collections.abc import Mapping
from typing import Any

import httpx

from legi_rag.domain.ports import ProviderError

_RETRYABLE = frozenset({408, 429, 500, 502, 503, 504})


def _error_code(response: httpx.Response | None) -> str:
    """Code d'erreur du fournisseur (« RESOURCE_EXHAUSTED »). Jamais son message, qui peut citer la question."""
    if response is None:
        return ""
    try:
        error = response.json()["error"]
        code = error.get("status") or error.get("type") or error.get("code")
    except (ValueError, KeyError, TypeError, AttributeError):
        return ""
    return code if isinstance(code, str) and re.fullmatch(r"[A-Za-z_]{3,40}", code) else ""


def post_json(
    client: httpx.Client,
    url: str,
    body: Mapping[str, Any],
    *,
    provider: str,
    deadline: float = 60.0,
    max_wait: float = 20.0,
) -> dict[str, Any]:
    """POST avec reprises exponentielles, abandonné après `deadline` secondes au total."""
    started = time.monotonic()
    wait = 1.0
    while True:
        try:
            response = client.post(url, json=body)
            problem = f"HTTP {response.status_code}" if response.is_error else None
            retryable = response.status_code in _RETRYABLE
        except httpx.TransportError as error:
            response, problem, retryable = None, type(error).__name__, True
        if response is not None and problem is None:
            data: dict[str, Any] = response.json()
            return data
        if not retryable or time.monotonic() - started + wait > deadline:
            raise ProviderError(f"{provider} : {problem} {_error_code(response)}".strip())
        time.sleep(wait)
        wait = min(wait * 2, max_wait)
