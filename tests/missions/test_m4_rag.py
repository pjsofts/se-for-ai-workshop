"""Mission 4: python -m pytest tests/missions/test_m4_rag.py"""

from agent.rag import search, tokenize


def test_tokenize_normalizes_persian():
    assert tokenize("سيم‌كارت") == tokenize("سیم کارت")  # Arabic yeh/kaf and the ZWNJ


def test_search_finds_the_right_article():
    assert search("چطور رومینگ را فعال کنم؟")[0]["source"] == "roaming.md"
    assert search("How do I get eSIM?")[0]["source"] == "esim.md"
    assert search("کد PUK")[0]["source"] == "puk.md"


def test_search_returns_sources_to_cite():
    result = search("ترابرد شماره")[0]
    assert set(result) >= {"source", "title", "text"}


def test_nothing_relevant_returns_nothing():
    assert search("zzzz qqqq") == []
