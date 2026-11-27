from __future__ import annotations

import os

import httpx

from .base import Provider, ProviderError, env_key


class OpenAICompatProvider(Provider):
    """OpenAI, OpenRouter and Ollama via an OpenAI-style chat endpoint (OPENAI_BASE_URL)."""
    name = "openai_compat"

    def __init__(self, model: str, client: httpx.Client | None = None):
        super().__init__(model)
        self.base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        local = "localhost" in self.base or "127.0.0.1" in self.base
        self.key = os.environ.get("OPENAI_API_KEY", "ollama") if local else env_key("OPENAI_API_KEY")
        self.client = client or httpx.Client(timeout=120)

    def complete(self, prompt: str, system: str | None = None) -> str:
        msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        r = self.client.post(f"{self.base}/chat/completions", headers={"Authorization": f"Bearer {self.key}"},
                             json={"model": self.model, "messages": msgs, "temperature": 0, "max_tokens": 700})
        if r.status_code != 200:
            raise ProviderError(f"openai_compat HTTP {r.status_code}: {r.text[:200]}")
        try:
            return r.json()["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError) as e:
            raise ProviderError(f"openai_compat: unexpected response shape ({e})") from e
