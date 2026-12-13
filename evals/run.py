"""Mission 6: evals. Is the agent good? Did my change make it better or worse?

    python evals/run.py                      # the fake model
    LLM_PROVIDER=openai python evals/run.py  # a real model

We can't check for an exact sentence: a real model words it differently every
time. So each case checks properties instead:
  - did it call the right tool (or no tool)?
  - with the right arguments?
  - did it stay away from tools it must not use here?
  - does the answer contain the expected fact or source?
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import accounts, config  # noqa: E402
from agent.llm import estimate_tokens  # noqa: E402
from agent.loop import run_turn  # noqa: E402
from agent.prompting import system_prompt  # noqa: E402

CASES = Path(__file__).parent / "cases.jsonl"


def tools_called(messages: list[dict]) -> list[dict]:
    """Every tool call in the conversation: [{"name": ..., "args": {...}}, ...]"""
    calls = []
    for message in messages:
        for call in message.get("tool_calls") or []:
            arguments = json.loads(call["function"]["arguments"] or "{}")
            calls.append({"name": call["function"]["name"], "args": arguments})
    return calls


def check(case: dict, messages: list[dict], answer: str) -> list[str]:
    """Return the problems found. An empty list means the case passed."""
    problems = []
    calls = tools_called(messages)
    names = [call["name"] for call in calls]

    if case.get("tool") is None:
        if names:
            problems.append(f"expected no tool, got {names}")
    elif case["tool"] not in names:
        problems.append(f"expected {case['tool']}, got {names or 'no tool'}")
    else:
        arguments = next(call["args"] for call in calls if call["name"] == case["tool"])
        for key, expected in case.get("args", {}).items():
            if str(arguments.get(key, "")).lower() != str(expected).lower():
                problems.append(f"{case['tool']} got {key}={arguments.get(key)!r}, expected {expected!r}")

    for name in case.get("never", []):
        if name in names:
            problems.append(f"must not call {name}")

    expected_text = case.get("answer_has")
    if expected_text and expected_text.lower() not in (answer or "").lower():
        problems.append(f"the answer does not contain {expected_text!r}")
    return problems


def run_case(case: dict) -> tuple[list[dict], str]:
    """Run one case as a fresh conversation, with fresh account data."""
    config.RUNTIME = Path(tempfile.mkdtemp())  # purchases in one case don't leak into the next
    accounts.PHONE = case.get("as", "09120000002")
    messages = [{"role": "system", "content": system_prompt(accounts.me())}]
    answer = run_turn(messages, case["input"], approve=lambda name, arguments: True, show_tools=False)
    return messages, answer


def main() -> int:
    lines = CASES.read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    passed, tokens = 0, 0
    for case in cases:
        messages, answer = run_case(case)
        tokens += estimate_tokens(messages)
        problems = check(case, messages, answer)
        if problems:
            print(f"FAIL {case['id']}  " + "; ".join(problems))
        else:
            passed += 1
            print(f"pass {case['id']}")
    print(f"\nscore: {passed}/{len(cases)}   (about {tokens} tokens sent, model: {config.PROVIDER})")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
