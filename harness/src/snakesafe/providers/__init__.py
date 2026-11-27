from .base import Provider, ProviderError


def get_provider(name: str, model: str) -> Provider:
    if name == "gemini":
        from .gemini import GeminiProvider
        return GeminiProvider(model)
    if name == "anthropic":
        from .anthropic import AnthropicProvider
        return AnthropicProvider(model)
    if name in ("openai", "openrouter", "ollama", "openai_compat"):
        from .openai_compat import OpenAICompatProvider
        return OpenAICompatProvider(model)
    raise ProviderError(f"unknown provider {name!r}; use gemini, anthropic or openai_compat")


__all__ = ["Provider", "ProviderError", "get_provider"]
