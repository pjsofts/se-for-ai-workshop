"""Mission 4: RAG from scratch.

Retrieval-Augmented Generation = search first, then let the model answer
from what you found, and cite it. The "retrieval" here is plain keyword
search over the help articles in data/faq/. No vector database: week 4
covers embeddings and the advanced versions. The idea is the same.
"""

import re

from agent.config import DATA

# Persian text has several spellings of the same letters, and a zero-width
# non-joiner inside words. Normalize before comparing.
_NORMALIZE = str.maketrans({"ي": "ی", "ك": "ک", "‌": " ", "ۀ": "ه", "ة": "ه"})
_STOPWORDS = {"و", "در", "به", "از", "که", "را", "با", "این", "آن", "است", "برای", "یک", "من", "چطور", "چگونه",
              "آیا", "می", "را", "the", "a", "an", "is", "to", "of", "in", "how", "do", "i", "my", "what", "can"}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"\w+", text.translate(_NORMALIZE).lower())
    return [w for w in words if w not in _STOPWORDS and len(w) > 1]


def load_docs() -> list[dict]:
    docs = []
    for path in sorted((DATA / "faq").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        docs.append({"source": path.name, "title": title, "text": text, "tokens": tokenize(text)})
    return docs


def search(query: str, k: int = 2) -> list[dict]:
    """Score every document by how many query words it contains (a word in the
    title counts double), and return the best k with their source file."""
    # MISSION 4:
    #   q = set(tokenize(query))
    #   for each doc in load_docs(): score = how often the query words appear in doc["tokens"]
    #                                        + 2 for each query word in the title
    #   keep docs with score > 0, sort best first, return the top k as
    #   {"source": ..., "title": ..., "text": first 600 characters}
    raise NotImplementedError("mission 4: search")
