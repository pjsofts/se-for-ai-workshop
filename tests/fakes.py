"""Test doubles. No network, no key, no cost, the same result every run."""

from app.llm.providers import Completion


class FakeLLM:
    """Stands in for the gateway: returns scripted replies, in order."""

    def __init__(self, replies):
        self.replies = iter(replies)
        self.calls: list[list[dict]] = []

    def complete(self, messages, **kwargs):
        self.calls.append(messages)
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return reply


class ScriptedProvider:
    """Stands in for a provider: each call raises or answers from the script."""

    def __init__(self, script):
        self.script = list(script)
        self.models: list[str] = []

    def complete(self, model, messages, *, timeout, max_tokens):
        self.models.append(model)
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return Completion(step, in_tokens=10, out_tokens=5)
