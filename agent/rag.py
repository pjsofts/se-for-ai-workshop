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
    # MISSION 4 (about 12 lines):
    #   query_words = set(words(query))
    #   for each article in load_articles():
    #       article_words = words(article["text"]);  title_words = set(words(article["title"]))
    #       score = how many times each query word is in article_words, added up
    #             + 2 for each query word that is also in title_words
    #       keep (score, article) if score > 0
    #   sort best first; for the top ones return
    #       {"source": ..., "title": ..., "text": the first 600 characters}
    #   (nothing matched -> return an empty list)
    raise NotImplementedError("mission 4: search")
