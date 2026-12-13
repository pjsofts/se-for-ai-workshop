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
    # MISSION 6a (about 18 lines). Add a short text to problems for each check that fails:
    #   calls = tools_called(messages);  names = [call["name"] for call in calls]
    #   1. case["tool"] is None   -> any tool call is a problem
    #      otherwise              -> case["tool"] must be in names
    #   2. the arguments of that call must match case.get("args", {})   (compare as lower-case strings)
    #   3. no name in case.get("never", []) may be in names
    #   4. case.get("answer_has") must be in the answer (ignore upper/lower case)
    #   return problems
    # MISSION 6b: add three cases of your own to evals/cases.jsonl. One should expect NO tool.
    raise NotImplementedError("mission 6: check")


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
