"""Same prompt, five runs: count the different answers. Needs LLM_PROVIDER=openai.

    uv run python scripts/nondeterminism.py "My bill is high and the internet is slow"
"""

import sys

from app.llm.client import build_client
from app.service import triage

text = " ".join(sys.argv[1:]) or "My bill is higher than usual and my internet is slow too"
llm = build_client()
answers = [triage(text, llm) for _ in range(5)]
for a in answers:
    print(a.model_dump_json())
print("distinct:", len({a.model_dump_json() for a in answers}))
