"""Setup check: these pass on a fresh clone, with no key and no internet."""

import json

from app.config import load_settings
from app.llm.providers import FakeProvider
from app.prompting import load_prompt


def test_settings_load():
    assert load_settings().timeout > 0


def test_prompt_renders():
    text = load_prompt("triage.v1", schema="{}")
    assert "{}" in text and "{{" not in text


def test_fake_provider_answers_like_a_model():
    messages = [{"role": "user", "content": "<ticket>My SIM card is not working</ticket>"}]
    result = FakeProvider().complete("any", messages, timeout=5, max_tokens=100)
    body = result.text.removeprefix("```json").removesuffix("```")
    assert json.loads(body)["category"] == "sim"
