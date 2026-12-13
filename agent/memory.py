"""Mission 5a: memory.

The messages array is short-term memory: it lives for one conversation.
Long-term memory is just storage: facts saved to a file (here) or a database,
and loaded into the system prompt when the next conversation starts.
"""

import json

from agent.config import RUNTIME

PATH = RUNTIME / "memory.json"


def load() -> list[str]:
    # MISSION 5a: read PATH (JSON {"facts": [...]}) and return the facts; no file yet -> []
    raise NotImplementedError("mission 5: memory.load")


def save(fact: str) -> None:
    # MISSION 5a: add the fact (no duplicates) and write {"facts": [...]} to PATH.
    # Create the RUNTIME folder first if it does not exist.
    raise NotImplementedError("mission 5: memory.save")


def clear() -> None:
    PATH.unlink(missing_ok=True)
