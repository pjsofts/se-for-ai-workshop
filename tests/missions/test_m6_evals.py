"""Mission 6: python -m pytest tests/missions/test_m6_evals.py"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evals"))

from run import check  # noqa: E402


def msgs_with_call(name, **args):
    return [{"role": "assistant", "content": None, "tool_calls": [
        {"id": "c1", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}]


def test_right_tool_and_answer_passes():
    case = {"tool": "get_plan", "args": {"phone": "0912"}, "answer_has": "50GB"}
    assert check(case, msgs_with_call("get_plan", phone="0912"), "Monthly 50GB") == []


def test_wrong_tool_fails():
    case = {"tool": "get_plan"}
    assert check(case, msgs_with_call("search_faq", query="x"), "") != []


def test_no_tool_expected():
    assert check({"tool": None}, [], "hello") == []
    assert check({"tool": None}, msgs_with_call("get_plan", phone="1"), "") != []
