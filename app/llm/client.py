"""The LLM gateway: the only module that talks to a provider.

Rule of this repo: nothing outside app/llm/ imports a provider SDK.

Everything about calling a model reliably lives here, so the service layer
sees either text or one clear exception:
  - an input budget, checked before any call
  - a timeout on every attempt
  - retries with exponential backoff and jitter (429, 5xx, timeouts)
  - a fallback model when the primary keeps failing
  - one structured log line per call
"""

import json
import logging
import random
import time
from typing import Protocol

from app import context
from app.config import Settings, load_settings
from app.llm.errors import (
    AllProvidersFailed,
    BudgetExceeded,
    RateLimited,
    ServerError,
    Timeout,
)
from app.llm.providers import (
    ChaosProvider,
    FakeProvider,
    OpenAICompatibleProvider,
    Provider,
    estimate_tokens,
)

log = logging.getLogger("llm")
if not log.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(_handler)
    log.setLevel(logging.INFO)


class LLM(Protocol):
    """What the service layer needs from a model: messages in, text out."""

    def complete(self, messages: list[dict], **kwargs) -> str: ...


def backoff(attempt: int, base: float = 0.5, cap: float = 8.0) -> float:
    """Full jitter: a random wait up to an exponentially growing ceiling.

    The randomness stops a thousand clients from retrying at the same instant.
    """
    return random.random() * min(cap, base * 2**attempt)


class LLMClient:
    def __init__(self, provider: Provider, settings: Settings, *, attempts: int = 3,
                 sleep=time.sleep):
        self.provider = provider
        self.settings = settings
        self.attempts = attempts
        self.sleep = sleep  # injectable, so tests don't wait
        self.models = [settings.model] + ([settings.fallback_model] if settings.fallback_model else [])

    def complete(self, messages: list[dict], *, prompt: str = "unknown",
                 max_in_tokens: int | None = None) -> str:
        started = time.perf_counter()
        record = {"request_id": context.request_id.get(), "prompt": prompt, "model": None,
                  "attempts": 0, "in_tokens": 0, "out_tokens": 0}

        # 1. Budget: refuse before spending anything.
        in_estimate = estimate_tokens("".join(m["content"] for m in messages))
        limit = max_in_tokens or self.settings.max_input_tokens
        if in_estimate > limit:
            self._log(record, started, "refused_over_budget", f"~{in_estimate} > {limit} tokens")
            raise BudgetExceeded(f"input is about {in_estimate} tokens, the limit is {limit}")

        # 2. Models in order, a few attempts each. Only retry what a retry can fix.
        last_error: Exception | None = None
        for model in self.models:  # primary, then fallback
            record["model"] = model
            for attempt in range(self.attempts):
                record["attempts"] += 1
                try:
                    result = self.provider.complete(
                        model, messages,
                        timeout=self.settings.timeout,
                        max_tokens=self.settings.max_output_tokens,
                    )
                except RateLimited as e:
                    last_error = e
                    self.sleep(e.retry_after or backoff(attempt))
                except (Timeout, ServerError) as e:
                    last_error = e
                    self.sleep(backoff(attempt))
                else:
                    record["in_tokens"], record["out_tokens"] = result.in_tokens, result.out_tokens
                    self._log(record, started, "ok")
                    return result.text

        self._log(record, started, "all_failed", f"{type(last_error).__name__}: {last_error}")
        raise AllProvidersFailed(f"{record['attempts']} attempts failed; last: {last_error}")

    def _log(self, record: dict, started: float, outcome: str, error: str | None = None) -> None:
        """One JSON line per call: enough to answer which prompt, what cost, how often."""
        s = self.settings
        record = dict(record)
        record["latency_ms"] = round((time.perf_counter() - started) * 1000)
        record["cost_usd"] = round(
            record["in_tokens"] * s.price_in_per_m / 1e6 + record["out_tokens"] * s.price_out_per_m / 1e6, 6)
        record["outcome"] = outcome
        if error:
            record["error"] = error[:200]
        log.info(json.dumps(record, ensure_ascii=False))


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
