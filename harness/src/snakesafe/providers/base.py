from __future__ import annotations

import os
import time
from abc import ABC, abstractmethod


class ProviderError(Exception):
    pass


class Provider(ABC):
    name = "base"
    mode = "api"

    def __init__(self, model: str):
        self.model = model

    @abstractmethod
    def complete(self, prompt: str, system: str | None = None) -> str: ...


def env_key(var: str) -> str:
    v = os.environ.get(var, "").strip()
    if not v:
        raise ProviderError(f"{var} is not set. Export it in your shell; keys are never read from files in this repo.")
    return v


def with_retry(fn, tries: int = 4, base: float = 2.0):
    last = None
    for i in range(tries):
        try:
            return fn()
        except ProviderError as e:
            last = e
            if "429" in str(e) or "503" in str(e) or "500" in str(e):
                time.sleep(base * (2 ** i))
                continue
            raise
    raise last  # type: ignore[misc]
