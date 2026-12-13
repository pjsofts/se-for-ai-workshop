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
    # MISSION 5a: read_all() gives {phone: [facts]}. Return this phone's facts, or [] if there are none.
    raise NotImplementedError("mission 5: memory.load")


def save(phone: str, fact: str) -> None:
    """Add a fact about this customer (no duplicates) and write the file."""
    # MISSION 5b (about 6 lines):
    #   everyone = read_all()
    #   add the fact to everyone[phone] (make the list if it isn't there; skip a fact that is already in it)
    #   config.RUNTIME.mkdir(exist_ok=True)
    #   write everyone to memory_file() as JSON (ensure_ascii=False keeps Persian readable)
    raise NotImplementedError("mission 5: memory.save")
