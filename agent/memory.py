"""Mission 5a: long-term memory.

The messages array is short-term memory: it is gone when the conversation ends.
Long-term memory is just storage: facts saved in a file (here) or a database,
and put into the system prompt when the next conversation starts.

Each customer has their own facts: {"09120000002": ["prefers weekly packages"], ...}
"""

import json

from agent import config


def memory_file():
    return config.RUNTIME / "memory.json"


def read_all() -> dict:
    if not memory_file().exists():
        return {}
    return json.loads(memory_file().read_text(encoding="utf-8"))


def load(phone: str) -> list[str]:
    """The facts we saved about this customer."""
    return read_all().get(phone, [])


def save(phone: str, fact: str) -> None:
    """Add a fact about this customer (no duplicates) and write the file."""
    everyone = read_all()
    facts = everyone.setdefault(phone, [])
    if fact not in facts:
        facts.append(fact)
    config.RUNTIME.mkdir(exist_ok=True)
    memory_file().write_text(json.dumps(everyone, ensure_ascii=False, indent=2), encoding="utf-8")
