"""Mission 6: evals. Is the agent good, and did my change make it better or worse?

    python evals/run.py                     # fake model
    LLM_PROVIDER=openai python evals/run.py # a real model

Each case is checked by properties, not by an exact sentence:
  - did it call the right tool (or no tool)?
  - with the right arguments?
  - does the final answer contain the expected fact or source?
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.conversation import Conversation  # noqa: E402
from agent.llm import build_llm, estimate_tokens  # noqa: E402
from agent.loop import run_turn  # noqa: E402

CASES = Path(__file__).parent / "cases.jsonl"


def tools_called(messages: list[dict]) -> list[dict]:
    calls = []
    for m in messages:
        for c in m.get("tool_calls") or []:
            calls.append({"name": c["function"]["name"], "args": json.loads(c["function"]["arguments"] or "{}")})
    return calls


def check(case: dict, messages: list[dict], answer: str) -> list[str]:
    """Return the problems found; an empty list means the case passed."""
    problems = []
    calls = tools_called(messages)
    names = [c["name"] for c in calls]

    if case.get("tool") is None:
        if names:
            problems.append(f"expected no tool, got {names}")
    elif case["tool"] not in names:
        problems.append(f"expected tool {case['tool']}, got {names or 'none'}")
    else:
        args = next(c["args"] for c in calls if c["name"] == case["tool"])
        for key, value in case.get("args", {}).items():
            if str(args.get(key, "")).lower() != str(value).lower():
                problems.append(f"{case['tool']}.{key} = {args.get(key)!r}, expected {value!r}")

    if case.get("answer_has") and case["answer_has"].lower() not in (answer or "").lower():
        problems.append(f"answer does not contain {case['answer_has']!r}")
    return problems


def main() -> int:
    llm = build_llm()
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
    passed, tokens = 0, 0
    for case in cases:
        conv = Conversation()
        answer = run_turn(conv, llm, case["input"], approve=lambda name, args: True, log=lambda *a: None)
        tokens += estimate_tokens(conv.messages)
        problems = check(case, conv.messages, answer)
        if problems:
            print(f"FAIL {case['id']}  " + "; ".join(problems))
        else:
            passed += 1
            print(f"pass {case['id']}")
    print(f"\nscore: {passed}/{len(cases)}   (about {tokens} tokens sent)")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
