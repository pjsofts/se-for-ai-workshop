"""Mission 5a: memory.

The messages array is short-term memory: it lives for one conversation.
Long-term memory is just storage: facts saved to a file (here) or a database,
and loaded into the system prompt when the next conversation starts.
"""

import json

from agent.config import RUNTIME

PATH = RUNTIME / "memory.json"


def load() -> list[str]:
    if not PATH.exists():
        return []
    return json.loads(PATH.read_text(encoding="utf-8"))["facts"]


def save(fact: str) -> None:
    facts = load()
    if fact not in facts:
        facts.append(fact)
    RUNTIME.mkdir(exist_ok=True)
    PATH.write_text(json.dumps({"facts": facts}, ensure_ascii=False, indent=2), encoding="utf-8")


def clear() -> None:
    PATH.unlink(missing_ok=True)
