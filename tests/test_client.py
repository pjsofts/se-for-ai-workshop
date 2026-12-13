"""The gateway's reliability rules, with a scripted provider and no real waiting."""

import pytest

from app.config import load_settings
from app.llm.client import LLMClient
from app.llm.errors import AllProvidersFailed, BudgetExceeded, RateLimited, ServerError, Timeout
from tests.fakes import ScriptedProvider

MESSAGES = [{"role": "user", "content": "<ticket>hi</ticket>"}]


def make_client(script, fallback=None, **settings):
    s = load_settings()
    s = s.__class__(**{**s.__dict__, "fallback_model": fallback, **settings})
    provider = ScriptedProvider(script)
    return LLMClient(provider, s, sleep=lambda seconds: None), provider


def test_retries_then_succeeds():
    client, _ = make_client([RateLimited(retry_after=1), ServerError(), "answer"])
    assert client.complete(MESSAGES) == "answer"


def test_falls_back_to_the_second_model():
    client, provider = make_client([Timeout()] * 3 + ["from fallback"], fallback="backup")
    assert client.complete(MESSAGES) == "from fallback"
    assert provider.models[-1] == "backup"


def test_gives_up_with_one_clear_error():
    client, _ = make_client([ServerError()] * 3)
    with pytest.raises(AllProvidersFailed):
        client.complete(MESSAGES)


def test_budget_is_checked_before_any_call():
    client, provider = make_client(["never used"], max_input_tokens=5)
    with pytest.raises(BudgetExceeded):
        client.complete([{"role": "user", "content": "x" * 1000}])
    assert provider.models == []  # nothing was sent, nothing was paid
