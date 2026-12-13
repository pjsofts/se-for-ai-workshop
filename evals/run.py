"""The golden set: 10 real cases, checked by properties, not exact strings.

    LLM_PROVIDER=openai uv run python evals/run.py

Run it before merging a prompt or model change. Every bad answer a user
reports becomes a new line in golden.jsonl. Week 8 goes much deeper.
"""

import json
import sys
from pathlib import Path

from app.llm.client import build_client
from app.service import TriageFailed, triage

llm = build_client()
cases = [json.loads(line) for line in
         (Path(__file__).parent / "golden.jsonl").read_text(encoding="utf-8").splitlines()]

passed = 0
for case in cases:
    try:
        t = triage(case["text"], llm)
    except TriageFailed as e:
        print(f"FAIL {case['id']}  triage failed: {e.reason[:80]}")
        continue
    problems = []
    if t.category != case["category"]:
        problems.append(f"category {t.category} != {case['category']}")
    if t.urgency not in case["urgency_in"]:
        problems.append(f"urgency {t.urgency} not in {case['urgency_in']}")
    if "language" in case and t.language != case["language"]:
        problems.append(f"language {t.language} != {case['language']}")
    if problems:
        print(f"FAIL {case['id']}  " + "; ".join(problems))
    else:
        passed += 1
        print(f"pass {case['id']}")

print(f"\n{passed}/{len(cases)} passed")
sys.exit(0 if passed == len(cases) else 1)
