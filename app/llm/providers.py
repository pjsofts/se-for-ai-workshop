"""Providers: the things that actually produce text.

- OpenAICompatibleProvider: any OpenAI-compatible API (OpenAI, OpenRouter,
  local gateways, Ollama...). Switch with LLM_BASE_URL, no code change.
- FakeProvider: a keyword classifier that answers like a model would.
  No key, no internet, same answer every time.
- ChaosProvider: wraps another provider and fails on purpose (block 3).

Every provider returns a Completion or raises one of app.llm.errors.
"""

import hashlib
import json
import random
import re
import threading
import time
from dataclasses import dataclass
from typing import Protocol

from app.llm.errors import RateLimited, ServerError, Timeout


@dataclass
class Completion:
    text: str
    in_tokens: int
    out_tokens: int


class Provider(Protocol):
    def complete(
        self, model: str, messages: list[dict], *, timeout: float, max_tokens: int
    ) -> Completion: ...


def estimate_tokens(text: str) -> int:
    """A rough estimate: about 3 characters per token.

    Good enough for a budget check. Real tokenizers differ by model and
    by language (Persian often needs more tokens than English).
    """
    return max(1, len(text) // 3)


# --------------------------------------------------------------------------
# The real one
# --------------------------------------------------------------------------


class OpenAICompatibleProvider:
    def __init__(self, base_url: str | None, api_key: str):
        import openai

        self._openai = openai
        # max_retries=0: retries are the gateway's job, not the SDK's.
        self.client = openai.OpenAI(base_url=base_url, api_key=api_key or "missing", max_retries=0)

    def complete(self, model, messages, *, timeout, max_tokens):
        openai = self._openai
        try:
            resp = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                max_tokens=max_tokens,
                timeout=timeout,
            )
        except openai.APITimeoutError as e:
            raise Timeout(str(e)) from e
        except openai.RateLimitError as e:
            raise RateLimited(str(e), retry_after=_retry_after(e)) from e
        except openai.APIConnectionError as e:
            raise ServerError(str(e)) from e
        except openai.APIStatusError as e:
            if e.status_code >= 500:
                raise ServerError(str(e)) from e
            raise  # 400, 401, 404...: retrying will not help
        usage = resp.usage
        return Completion(
            text=resp.choices[0].message.content or "",
            in_tokens=usage.prompt_tokens if usage else 0,
            out_tokens=usage.completion_tokens if usage else 0,
        )


def _retry_after(error) -> float | None:
    try:
        return float(error.response.headers.get("retry-after"))
    except (AttributeError, TypeError, ValueError):
        return None


# --------------------------------------------------------------------------
# The fake one
# --------------------------------------------------------------------------

_KEYWORDS = {
    "sim": ["sim", "pin", "puk", "سیم‌کارت", "سیم کارت"],
    "billing": ["charge", "refund", "bill", "invoice", "payment",
                "قبض", "شارژ", "هزینه", "مبلغ", "حساب"],
    "package": ["package", "plan", "bundle", "بسته"],
    "network": ["internet", "slow", "signal", "network", "coverage", "4g", "5g",
                "اینترنت", "آنتن", "سرعت", "شبکه"],
}
_HIGH = ["urgent", "right now", "immediately", "not working", "stopped working", "blocked",
         "فوری", "کار نمی‌کند", "قطع"]
_MEDIUM = ["slow", "twice", "refund", "charged", "کم شده", "بیشتر", "سرعت"]


def _norm(text: str) -> str:
    # Persian text uses a zero-width non-joiner inside words; ignore it.
    return text.lower().replace("‌", "").replace(" ", "")


def _has(text: str, words: list[str]) -> bool:
    t = _norm(text)
    return any(_norm(w) in t for w in words)


class FakeProvider:
    """Answers like a model would, from keywords. Deterministic."""

    def complete(self, model, messages, *, timeout, max_tokens):
        prompt = "\n".join(m["content"] for m in messages)
        match = re.search(r"<ticket>\s*(.*?)\s*</ticket>", prompt, re.S)
        ticket = match.group(1) if match else messages[-1]["content"]

        if _has(ticket, _KEYWORDS["sim"]):
            category = "sim"
        elif _has(ticket, _KEYWORDS["billing"]):
            category = "billing"
        elif _has(ticket, _KEYWORDS["package"]):
            category = "other"
        elif _has(ticket, _KEYWORDS["network"]):
            category = "network"
        else:
            category = "other"

        if _has(ticket, _HIGH):
            urgency = "high"
        elif _has(ticket, _MEDIUM):
            urgency = "medium"
        else:
            urgency = "low"

        answer = {"category": category, "urgency": urgency, "summary": ticket[:120]}
        if '"language"' in prompt:  # only if the schema in the prompt asks for it
            answer["language"] = "fa" if re.search(r"[؀-ۿ]", ticket) else "en"

        text = json.dumps(answer, ensure_ascii=False)
        # Like real models, it sometimes wraps the JSON in a code fence.
        if int(hashlib.sha1(ticket.encode()).hexdigest(), 16) % 3 == 0:
            text = f"```json\n{text}\n```"

        return Completion(text, estimate_tokens(prompt), estimate_tokens(text))


# --------------------------------------------------------------------------
# The chaos one
# --------------------------------------------------------------------------


class ChaosProvider:
    """Wraps a provider and fails on purpose. Seeded, so everyone sees the same run.

    fail:      share of calls that raise Timeout, RateLimited or ServerError
    slow:      share of calls that take slow_seconds (a Timeout if that is
               longer than the call's timeout)
    bad_json:  share of calls whose answer is broken
    """

    def __init__(self, inner: Provider, *, fail: float, slow: float, bad_json: float,
                 slow_seconds: float, seed: int):
        self.inner = inner
        self.fail, self.slow, self.bad_json = fail, slow, bad_json
        self.slow_seconds = slow_seconds
        self.rng = random.Random(seed)
        self.lock = threading.Lock()

    def complete(self, model, messages, *, timeout, max_tokens):
        with self.lock:
            roll, pick = self.rng.random(), self.rng.random()

        if roll < self.fail:
            if pick < 0.4:
                raise RateLimited("chaos: 429 Too Many Requests", retry_after=0.2)
            if pick < 0.7:
                raise ServerError("chaos: 503 Service Unavailable")
            time.sleep(min(timeout, 0.5))
            raise Timeout("chaos: request timed out")

        if roll < self.fail + self.slow:
            if self.slow_seconds > timeout:
                time.sleep(timeout)
                raise Timeout(f"chaos: no answer within {timeout}s")
            time.sleep(self.slow_seconds)

        result = self.inner.complete(model, messages, timeout=timeout, max_tokens=max_tokens)

        if roll >= 1 - self.bad_json:
            if pick < 0.34:
                result.text = "Sure! Here is the JSON you asked for:\n" + result.text[: len(result.text) // 2]
            elif pick < 0.67:
                result.text = result.text.replace('"category": "', '"category": "urgent-')
            else:
                result.text = "I'm sorry, I can't help with that ticket."
        return result
