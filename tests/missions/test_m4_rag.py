"""Mission 4: pytest tests/missions/test_m4_rag.py"""

from agent.rag import search, words


def test_words_are_normalized_for_persian():
    assert words("سيم‌كارت") == words("سیم کارت")  # Arabic yeh and kaf, and the half-space


def test_search_finds_the_right_article():
    assert search("چطور رومینگ را فعال کنم؟")[0]["source"] == "roaming.md"
    assert search("How do I get eSIM?")[0]["source"] == "esim.md"
    assert search("کد PUK")[0]["source"] == "puk.md"


def test_search_returns_the_source_to_cite():
    result = search("ترابرد شماره")[0]
    assert set(result) >= {"source", "title", "text"}


def test_nothing_relevant_returns_nothing():
    assert search("zzzz qqqq") == []
