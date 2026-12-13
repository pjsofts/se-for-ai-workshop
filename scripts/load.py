"""Exercise 3: send many requests through the service and count what happened.

    LLM_PROVIDER=chaos uv run python scripts/load.py --requests 50

Done when crashed == 0: every request ends in a Ticket or a clear TriageFailed.
"""

import argparse
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app import context
from app.llm.client import build_client
from app.service import TriageFailed, triage

parser = argparse.ArgumentParser()
parser.add_argument("--requests", type=int, default=50)
parser.add_argument("--workers", type=int, default=10)
args = parser.parse_args()

texts = [json.loads(line)["text"] for line in
         Path("data/tickets.jsonl").read_text(encoding="utf-8").splitlines()]
llm = build_client()


def one(i: int) -> str:
    context.request_id.set(f"load-{i:03d}")
    # A distinct text per request, so the cache does not hide the failures.
    text = f"{texts[i % len(texts)]} (#{i})"
    try:
        triage(text, llm)
        return "ok"
    except TriageFailed:
        return "triage_failed (clear failure)"
    except Exception as e:  # anything else is a crash
        return f"CRASHED: {type(e).__name__}"


with ThreadPoolExecutor(args.workers) as pool:
    results = Counter(pool.map(one, range(args.requests)))

for outcome, count in results.most_common():
    print(f"{count:4d}  {outcome}")
crashed = sum(c for o, c in results.items() if o.startswith("CRASHED"))
print("\ncrashed:", crashed)
