"""Setup check: `pytest` should print `3 passed` on a fresh download, with no key and no internet."""

from agent import config, llm


def test_settings_load():
    assert config.TIMEOUT > 0


def test_sample_data_is_there():
    assert (config.DATA / "accounts.json").exists()
    assert (config.DATA / "packages.json").exists()
    assert len(list((config.DATA / "faq").glob("*.md"))) >= 8


def test_fake_model_answers():
    reply = llm.chat([{"role": "user", "content": "سلام"}])
    assert reply["role"] == "assistant" and reply["content"]
