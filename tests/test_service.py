"""The service's logic, with a fake LLM: what does OUR code do with each kind of reply?"""

import pytest

from app.llm.errors import AllProvidersFailed, BudgetExceeded
from app.service import TriageFailed, extract_json, triage
from tests.fakes import FakeLLM

GOOD = '{"category": "sim", "urgency": "high", "summary": "SIM stopped working", "language": "en"}'


def test_valid_reply_becomes_a_ticket():
    ticket = triage("My SIM stopped working", llm=FakeLLM([GOOD]))
    assert ticket.category == "sim"
    assert ticket.urgency == "high"


def test_repairs_bad_json():
    llm = FakeLLM(["Sure! Here you go", GOOD])
    ticket = triage("My SIM stopped working", llm=llm)
    assert ticket.category == "sim"
    # the second call carried the validation error back to the model
    assert "Invalid" in llm.calls[1][-1]["content"]


def test_two_bad_replies_raise_triage_failed():
    with pytest.raises(TriageFailed):
        triage("My SIM stopped working", llm=FakeLLM(["nope", "still nope"]))


def test_invented_category_is_rejected():
    invented = GOOD.replace('"sim"', '"urgent-sim"')
    with pytest.raises(TriageFailed):
        triage("My SIM stopped working", llm=FakeLLM([invented, invented]))


def test_code_fences_are_stripped():
    assert extract_json(f"```json\n{GOOD}\n```") == GOOD


def test_model_outage_is_a_clear_failure():
    with pytest.raises(TriageFailed, match="model unavailable"):
        triage("My SIM stopped working", llm=FakeLLM([AllProvidersFailed("down")]))


def test_too_long_is_a_clear_failure():
    with pytest.raises(TriageFailed, match="too long"):
        triage("x", llm=FakeLLM([BudgetExceeded("too big")]))


def test_persian_ticket_gets_language_fa():
    reply = '{"category": "sim", "urgency": "high", "summary": "سیم‌کارت کار نمی‌کند", "language": "fa"}'
    ticket = triage("سیم‌کارتم کار نمی‌کند", llm=FakeLLM([reply]))
    assert ticket.language == "fa"
