from __future__ import annotations

import os

import httpx

from .base import Provider, ProviderError, env_key


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, model: str, client: httpx.Client | None = None):
        super().__init__(model)
        self.key = env_key("ANTHROPIC_API_KEY")
        self.base = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")
        self.client = client or httpx.Client(timeout=120)

    def complete(self, prompt: str, system: str | None = None) -> str:
        body = {"model": self.model, "max_tokens": 700, "temperature": 0,
                "messages": [{"role": "user", "content": prompt}]}
        if system:
            body["system"] = system
        r = self.client.post(f"{self.base}/v1/messages", json=body,
                             headers={"x-api-key": self.key, "anthropic-version": "2023-06-01"})
        if r.status_code != 200:
            raise ProviderError(f"anthropic HTTP {r.status_code}: {r.text[:200]}")
        try:
            return "".join(b.get("text", "") for b in r.json()["content"])
        except (KeyError, TypeError) as e:
            raise ProviderError(f"anthropic: unexpected response shape ({e})") from e
