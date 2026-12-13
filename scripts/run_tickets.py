"""Exercise 1 check: run triage() on the 10 sample tickets.

    uv run python scripts/run_tickets.py
Done when every ticket prints a valid Ticket or TriageFailed, and nothing crashes.
"""

import json
from pathlib import Path

from app.llm.client import build_client
from app.service import TriageFailed, triage

llm = build_client()
for line in Path("data/tickets.jsonl").read_text(encoding="utf-8").splitlines():
    item = json.loads(line)
    try:
        ticket = triage(item["text"], llm)
        print(item["id"], "OK    ", ticket.model_dump_json())
    except TriageFailed as e:
        print(item["id"], "FAILED", e)
