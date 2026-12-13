"""Setup check: `pytest` should print `3 passed` on a fresh download, with no key and no internet."""

from agent.config import DATA, load_settings
from agent.llm import FakeLLM


def test_settings_load():
    assert load_settings().timeout > 0


def test_sample_data_is_there():
    assert (DATA / "customers.json").exists()
    assert len(list((DATA / "faq").glob("*.md"))) >= 8


def test_fake_model_answers():
    reply = FakeLLM().chat([{"role": "user", "content": "سلام"}])
    assert reply["role"] == "assistant" and reply["content"]
