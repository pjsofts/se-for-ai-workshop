"""The model: one function, chat(messages, tools) -> the assistant's message.

That is all an LLM API call is: you send the WHOLE conversation (the messages
array) plus the tools the model may use, and you get back one new message.
The model keeps nothing between calls. Your code owns the conversation.

Two implementations with the same interface:
- OpenAICompatibleLLM: any OpenAI-compatible API (choose it with LLM_BASE_URL)
- FakeLLM: rule-based, no key, no internet, same answer every time.
  It even asks for tools the way a real model does, so every mission
  works offline.
"""

import json
import re
from typing import Protocol

from agent.config import Settings, load_settings


class LLM(Protocol):
    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict: ...


def estimate_tokens(messages: list[dict]) -> int:
    """Rough: about 3 characters per token. Real tokenizers differ by model and
    language (Persian usually needs more tokens than English)."""
    chars = sum(len(m.get("content") or "") + len(json.dumps(m.get("tool_calls", ""))) for m in messages)
    return chars // 3


# --------------------------------------------------------------------------
# The real one
# --------------------------------------------------------------------------


class OpenAICompatibleLLM:
    def __init__(self, settings: Settings):
        from openai import OpenAI

        self.settings = settings
        self.client = OpenAI(base_url=settings.base_url, api_key=settings.api_key or "missing",
                             max_retries=2, timeout=settings.timeout)
        self.last_usage = (0, 0)

    def chat(self, messages, tools=None):
        kwargs = {"model": self.settings.model, "messages": messages, "temperature": 0}
        if tools:
            kwargs["tools"] = tools
        resp = self.client.chat.completions.create(**kwargs)
        if resp.usage:
            self.last_usage = (resp.usage.prompt_tokens, resp.usage.completion_tokens)
        msg = resp.choices[0].message
        reply = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            reply["tool_calls"] = [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in msg.tool_calls
            ]
        return reply


# --------------------------------------------------------------------------
# The fake one
# --------------------------------------------------------------------------

PHONE = re.compile(r"09\d{9}")
CITIES = {"تهران": "Tehran", "اصفهان": "Isfahan", "شیراز": "Shiraz", "مشهد": "Mashhad", "تبریز": "Tabriz",
          "tehran": "Tehran", "isfahan": "Isfahan", "shiraz": "Shiraz", "mashhad": "Mashhad", "tabriz": "Tabriz"}
NAME_IS = re.compile(r"(?:my name is|اسم من|اسمم)\s+([^\s.,!؟?،]+)", re.I)
ASKS_NAME = re.compile(r"(what'?s my name|what is my name|اسمم چیه|اسم من چیست|اسمم چیست)", re.I)


def _norm(text: str) -> str:
    return (text or "").lower().replace("‌", " ")


def _has(text: str, words: list[str]) -> bool:
    t = _norm(text)
    return any(_norm(w) in t for w in words)


class FakeLLM:
    """A rule-based stand-in for a model. Deterministic and offline."""

    def __init__(self):
        self.calls = 0
        self.last_usage = (0, 0)

    def chat(self, messages, tools=None):
        self.calls += 1
        reply = self._reply(messages, tools or [])
        self.last_usage = (estimate_tokens(messages), estimate_tokens([reply]))
        return reply

    def _reply(self, messages, tools):
        # A summarization request (mission 5)
        if messages[0]["role"] == "system" and messages[0]["content"].startswith("SUMMARIZE"):
            kept = []
            for line in messages[-1]["content"].splitlines():
                if line.startswith("- "):          # lines of an earlier summary
                    kept.append(line)
                elif line.startswith("user:"):
                    kept.append("- " + line[5:].strip()[:80])
            return {"role": "assistant", "content": "\n".join(kept[-10:])}

        last = messages[-1]

        # After tools ran: answer from their results
        if last["role"] == "tool":
            results = []
            for m in reversed(messages):
                if m["role"] == "tool":
                    results.append(m["content"])
                elif m["role"] == "user":
                    break
            return {"role": "assistant", "content": "طبق اطلاعات سیستم: " + " | ".join(reversed(results))}

        text = last.get("content") or ""
        available = {t["function"]["name"] for t in tools}

        def call(name, args):
            return {"role": "assistant", "content": None, "tool_calls": [
                {"id": f"call_{self.calls}", "type": "function",
                 "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False)}}]}

        phone = PHONE.search(text)
        city = next((v for k, v in CITIES.items() if k in _norm(text)), None)

        if "save_memory" in available and _has(text, ["remember", "یادت باشه", "یادت باشد", "به خاطر بسپار"]):
            return call("save_memory", {"fact": text})
        if "create_ticket" in available and _has(text, ["complaint", "ticket", "شکایت", "تیکت", "پیگیری"]):
            return call("create_ticket", {"phone": phone.group(0) if phone else "", "summary": text[:120]})
        if "get_plan" in available and phone and _has(text, ["plan", "package", "balance", "بسته", "طرح", "اعتبار", "حجم"]):
            return call("get_plan", {"phone": phone.group(0)})
        if "check_outage" in available and city and _has(text, ["outage", "internet", "signal", "network",
                                                                 "قطع", "آنتن", "اینترنت", "شبکه"]):
            return call("check_outage", {"city": city})
        if "search_faq" in available and _has(text, ["how", "what", "why", "?", "چطور", "چگونه", "چیست", "چیه", "؟", "آیا"]) \
                and not ASKS_NAME.search(text):
            return call("search_faq", {"query": text})

        # Questions about the conversation itself: only answerable if the
        # earlier turns are still in the messages array.
        if ASKS_NAME.search(text):
            for m in reversed(messages[:-1]):
                found = NAME_IS.search(m.get("content") or "")
                if found:
                    return {"role": "assistant", "content": f"اسم شما {found.group(1)} است."}
            return {"role": "assistant", "content": "متأسفم، اسم شما را نمی‌دانم."}

        if NAME_IS.search(text):
            return {"role": "assistant", "content": f"خوشبختم {NAME_IS.search(text).group(1)}! چطور می‌توانم کمک کنم؟"}
        return {"role": "assistant", "content": "سلام! من دستیار پشتیبانی هستم. درباره بسته، قطعی شبکه یا سؤال‌های متداول بپرسید."}


def build_llm(settings: Settings | None = None) -> LLM:
    settings = settings or load_settings()
    if settings.provider == "fake":
        return FakeLLM()
    if settings.provider == "openai":
        return OpenAICompatibleLLM(settings)
    raise ValueError(f"Unknown LLM_PROVIDER {settings.provider!r}: use fake or openai")
