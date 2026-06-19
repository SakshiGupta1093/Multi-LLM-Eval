"""Thin async client over OpenRouter's OpenAI-compatible chat completions API.

Every model — Claude, GPT-4, Gemini, and the judge — is called through this
single code path. OpenRouter normalizes them all to the OpenAI chat schema.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx

from .config import Settings


@dataclass
class ChatResult:
    content: str
    latency_ms: int


class OpenRouterError(Exception):
    """Raised when a chat completion call fails (network, HTTP, or empty body)."""


class OpenRouterClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient):
        self._settings = settings
        self._client = client

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._settings.openrouter_api_key}",
            "Content-Type": "application/json",
            # OpenRouter attribution headers (optional, used for rankings).
            "HTTP-Referer": self._settings.openrouter_app_url,
            "X-Title": self._settings.openrouter_app_title,
        }

    async def chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
        temperature: float | None = None,
        response_format: dict | None = None,
    ) -> ChatResult:
        """Call one model and return its text content plus measured latency.

        Raises OpenRouterError on any failure so callers can attribute the
        error to a specific contestant.
        """
        payload: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens or self._settings.max_tokens,
        }
        if temperature is not None:
            payload["temperature"] = temperature
        if response_format is not None:
            payload["response_format"] = response_format

        url = f"{self._settings.openrouter_base_url}/chat/completions"
        start = time.perf_counter()
        try:
            resp = await self._client.post(url, headers=self._headers, json=payload)
        except httpx.RequestError as exc:
            raise OpenRouterError(f"network error calling {model}: {exc}") from exc

        latency_ms = int((time.perf_counter() - start) * 1000)

        if resp.status_code != 200:
            raise OpenRouterError(
                f"{model} returned HTTP {resp.status_code}: {resp.text[:500]}"
            )

        data = resp.json()
        # OpenRouter can surface upstream provider errors in a 200 body.
        if "error" in data and data["error"]:
            raise OpenRouterError(f"{model} provider error: {data['error']}")

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise OpenRouterError(
                f"{model} returned an unexpected response shape: {data}"
            ) from exc

        if not content:
            raise OpenRouterError(f"{model} returned empty content")

        return ChatResult(content=content, latency_ms=latency_ms)
