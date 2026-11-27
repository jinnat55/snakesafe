from __future__ import annotations

import httpx

from .base import Provider, ProviderError, env_key

BASE = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self, model: str, client: httpx.Client | None = None):
        super().__init__(model)
        self.key = env_key("GEMINI_API_KEY")
        self.client = client or httpx.Client(timeout=60)

    def complete(self, prompt: str, system: str | None = None) -> str:
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.0, "maxOutputTokens": 700}}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        r = self.client.post(f"{BASE}/models/{self.model}:generateContent", json=body,
                             headers={"x-goog-api-key": self.key})
        if r.status_code != 200:
            raise ProviderError(f"gemini HTTP {r.status_code}: {r.text[:200]}")
        try:
            return "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError) as e:
            raise ProviderError(f"gemini: unexpected response shape ({e})") from e
