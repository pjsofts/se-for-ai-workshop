"""Mission 2: python -m pytest tests/missions/test_m2_tools.py"""

import json

from agent.tools import FUNCTIONS, SCHEMAS, execute


def call(name, **args):
    return {"id": "c1", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def test_every_function_has_a_schema():
    names = {s["function"]["name"] for s in SCHEMAS}
    assert names == set(FUNCTIONS)
    plan = next(s for s in SCHEMAS if s["function"]["name"] == "get_plan")
    assert plan["function"]["parameters"]["required"] == ["phone"]


def test_execute_runs_the_function_and_returns_json():
    result = json.loads(execute(call("get_plan", phone="09120000001")))
    assert result["plan"] == "Monthly 50GB"


def test_errors_are_returned_as_data_not_raised():
    assert "unknown tool" in execute(call("delete_everything"))
    assert "bad arguments" in execute(call("get_plan", number="0912"))
    assert "no customer" in execute(call("get_plan", phone="09999999999"))
