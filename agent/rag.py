"""Mission 4: RAG from scratch.

RAG (Retrieval-Augmented Generation) means: search first, then let the model
answer from what you found, and name the source. Our search is plain keyword
search over the help articles in data/faq/. No vector database: week 4 covers
embeddings. The idea is the same.
"""

import re

from agent import config

# Persian has two spellings of some letters, and a half-space (ZWNJ) inside words.
# We make them all the same before we compare words.
SAME_LETTERS = str.maketrans({"ي": "ی", "ك": "ک", "‌": " ", "ۀ": "ه", "ة": "ه"})

STOPWORDS = {
    "و", "در", "به", "از", "که", "را", "با", "این", "آن", "است", "برای", "یک", "من", "چطور", "چگونه", "آیا", "می",
    "the", "a", "an", "is", "to", "of", "in", "how", "do", "i", "my", "what", "can",
}


def words(text: str) -> list[str]:
    """Split text into normalized words, without stopwords."""
    found = re.findall(r"\w+", text.translate(SAME_LETTERS).lower())
    return [word for word in found if word not in STOPWORDS and len(word) > 1]


def load_articles() -> list[dict]:
    articles = []
    for path in sorted((config.DATA / "faq").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        articles.append({"source": path.name, "title": title, "text": text})
    return articles


def search(query: str, top: int = 2) -> list[dict]:
    """Give each article a score, and return the best ones with their source file.

    score = how many times the query's words appear in the article
          + 2 for each query word in the title
    """
    query_words = set(words(query))
    scored = []
    for article in load_articles():
        article_words = words(article["text"])
        title_words = set(words(article["title"]))
        score = sum(article_words.count(word) for word in query_words) + 2 * len(query_words & title_words)
        if score > 0:
            scored.append((score, article))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    best = [article for score, article in scored[:top]]
    return [{"source": a["source"], "title": a["title"], "text": a["text"][:600]} for a in best]
