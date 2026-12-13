"""The LLM gateway: the only module that talks to a provider.

Rule of this repo: nothing outside app/llm/ imports a provider SDK.

Step 0: one call, no protection at all. Exercise 3 makes it reliable.
"""

from typing import Protocol

from app.config import Settings, load_settings
from app.llm.providers import (
    ChaosProvider,
    FakeProvider,
    OpenAICompatibleProvider,
    Provider,
)


class LLM(Protocol):
    """What the service layer needs from a model: messages in, text out."""

    def complete(self, messages: list[dict], **kwargs) -> str: ...


class LLMClient:
    def __init__(self, provider: Provider, settings: Settings):
        self.provider = provider
        self.settings = settings

    def complete(self, messages: list[dict], *, prompt: str = "unknown", **kwargs) -> str:
        result = self.provider.complete(
            self.settings.model,
            messages,
            timeout=self.settings.timeout,
            max_tokens=self.settings.max_output_tokens,
        )
        return result.text


def build_provider(settings: Settings, name: str | None = None) -> Provider:
    name = name or settings.provider
    if name == "fake":
        return FakeProvider()
    if name == "openai":
        return OpenAICompatibleProvider(settings.base_url, settings.api_key)
    if name == "chaos":
        return ChaosProvider(
            build_provider(settings, settings.chaos_inner),
            fail=settings.chaos_fail,
            slow=settings.chaos_slow,
            bad_json=settings.chaos_bad_json,
            slow_seconds=settings.chaos_slow_seconds,
            seed=settings.chaos_seed,
        )
    raise ValueError(f"Unknown LLM_PROVIDER: {name!r} (use fake, openai or chaos)")


def build_client(settings: Settings | None = None) -> LLMClient:
    settings = settings or load_settings()
    return LLMClient(build_provider(settings), settings)
