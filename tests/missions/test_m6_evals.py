"""Mission 6: pytest tests/missions/test_m6_evals.py"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evals"))

from run import check  # noqa: E402


def messages_with_call(name, **arguments):
    call = {"id": "c1", "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}
    return [{"role": "assistant", "content": None, "tool_calls": [call]}]


def test_right_tool_and_answer_passes():
    case = {"tool": "check_outage", "args": {"city": "Isfahan"}, "answer_has": "fiber"}
    assert check(case, messages_with_call("check_outage", city="Isfahan"), "A fiber cut") == []


def test_wrong_tool_fails():
    assert check({"tool": "my_account"}, messages_with_call("search_help", query="x"), "") != []


def test_wrong_arguments_fail():
    case = {"tool": "check_outage", "args": {"city": "Isfahan"}}
    assert check(case, messages_with_call("check_outage", city="Tehran"), "") != []


def test_no_tool_expected():
    assert check({"tool": None}, [], "hello") == []
    assert check({"tool": None}, messages_with_call("my_account"), "") != []


def test_a_forbidden_tool_fails():
    case = {"tool": "buy_package", "never": ["buy_package"]}
    assert check(case, messages_with_call("buy_package", package_id="W10"), "") != []


def test_missing_fact_in_the_answer_fails():
    assert check({"tool": None, "answer_has": "fiber"}, [], "no idea") != []
