"""Modèles de langage : Claude, Gemini, ou un modèle exécuté sur place (Ollama, vLLM, llama.cpp).

Tous respectent la même règle : une réponse coupée, bloquée ou vide lève ProviderError.
"""

from __future__ import annotations

from typing import Any, Literal

import httpx

from legi_rag.config import Provider, Settings
from legi_rag.domain.ports import Completion, LanguageModel, ProviderError

from .http import post_json

_MAX_TOKENS = 4000
_GEMINI_MAX_TOKENS = 8000  # Gemini compte sa réflexion dans cette limite
_DEADLINE = 90.0
_TIMEOUT = httpx.Timeout(60, connect=5)  # une adresse injoignable (IPv6 coupé) ne bloque pas une minute


def _complete(text: str, stop_reason: str | None, expected: str, model: str, usage: dict[str, int]) -> Completion:
    if stop_reason != expected or not text.strip():
        raise ProviderError(f"{model} : réponse incomplète ({stop_reason})")
    return Completion(text.strip(), model, usage)


class ClaudeModel:
    def __init__(self, model: str, api_key: str | None = None, client: Any = None) -> None:
        self.name = model
        if client is None:
            import anthropic

            client = anthropic.Anthropic(api_key=api_key, timeout=_DEADLINE, max_retries=3)
        self._client = client

    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        try:
            message = self._client.messages.create(
                model=self.name,
                max_tokens=_MAX_TOKENS,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        except Exception as error:
            raise ProviderError(f"{self.name} : {type(error).__name__}") from error
        text = "".join(b.text for b in message.content if b.type == "text")
        usage = {"input": message.usage.input_tokens, "output": message.usage.output_tokens}
        return _complete(text, message.stop_reason, "end_turn", self.name, usage)


class GeminiModel:
    def __init__(
        self,
        model: str,
        api_key: str,
        client: httpx.Client | None = None,
        *,
        thinking_level: Literal["low", "medium", "high"] | None = None,
    ) -> None:
        self.name = model
        self._thinking_level = thinking_level
        self._url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        self._client = client or httpx.Client(timeout=_TIMEOUT, headers={"x-goog-api-key": api_key})

    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        config: dict[str, Any] = {"maxOutputTokens": _GEMINI_MAX_TOKENS, "temperature": 0}
        if json_output:
            config["responseMimeType"] = "application/json"
        if self._thinking_level:
            config["thinkingConfig"] = {"thinkingLevel": self._thinking_level}
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": config,
        }
        data = post_json(self._client, self._url, body, provider=self.name, deadline=_DEADLINE)
        candidate = (data.get("candidates") or [{}])[0]
        parts = candidate.get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        meta = data.get("usageMetadata", {})
        # Les jetons de réflexion sont facturés comme la sortie, mais comptés à part.
        output = meta.get("candidatesTokenCount", 0) + meta.get("thoughtsTokenCount", 0)
        usage = {"input": meta.get("promptTokenCount", 0), "output": output}
        return _complete(text, candidate.get("finishReason"), "STOP", self.name, usage)


class LocalModel:
    """Serveur compatible OpenAI, sur la machine ou le réseau interne : rien ne sort de l'infrastructure."""

    def __init__(
        self, model: str, base_url: str, client: httpx.Client | None = None, *, deadline: float = _DEADLINE
    ) -> None:
        self.name = model
        self._deadline = deadline
        self._url = f"{base_url.rstrip('/')}/chat/completions"
        self._client = client or httpx.Client(timeout=deadline)

    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        body: dict[str, Any] = {
            "model": self.name,
            "temperature": 0,
            "max_tokens": _MAX_TOKENS,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        if json_output:
            body["response_format"] = {"type": "json_object"}
        data = post_json(self._client, self._url, body, provider=self.name, deadline=self._deadline)
        choice = (data.get("choices") or [{}])[0]
        meta = data.get("usage") or {}
        usage = {"input": meta.get("prompt_tokens", 0), "output": meta.get("completion_tokens", 0)}
        text = (choice.get("message") or {}).get("content") or ""
        return _complete(text, choice.get("finish_reason"), "stop", self.name, usage)


def create_language_model(
    settings: Settings, provider: Provider | None = None, *, quick: bool = False
) -> LanguageModel:
    """`quick` : peu de réflexion, pour une tâche simple comme la reformulation d'une question."""
    match provider or settings.llm:
        case "claude":
            return ClaudeModel(settings.claude_model, settings.require("anthropic_api_key"))
        case "gemini":
            return GeminiModel(
                settings.gemini_model,
                settings.require("gemini_api_key"),
                thinking_level="low" if quick else None,
            )
        case "local":
            return LocalModel(
                settings.local_llm_model, settings.local_llm_url, deadline=settings.local_llm_timeout
            )
