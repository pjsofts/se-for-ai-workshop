"""Mission 2: pytest tests/missions/test_m2_tools.py"""

import json

from agent import accounts
from agent.tools import FUNCTIONS, TOOLS, execute


def call(name, **arguments):
    return {"id": "c1", "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}


def schema(name):
    return next(tool["function"] for tool in TOOLS if tool["function"]["name"] == name)


def test_every_function_has_a_schema():
    assert {tool["function"]["name"] for tool in TOOLS} == set(FUNCTIONS)
    assert schema("buy_package")["parameters"]["required"] == ["package_id"]
    assert schema("search_help")["parameters"]["required"] == ["query"]
    assert schema("remember")["parameters"]["required"] == ["fact"]


def test_no_tool_takes_a_phone_number():
    # Who is logged in comes from the login, never from the model.
    for tool in TOOLS:
        assert "phone" not in tool["function"]["parameters"]["properties"]


def test_execute_runs_the_function_and_returns_json():
    result = json.loads(execute(call("my_account")))
    assert result["name"] == "Reza" and result["plan"] == "Weekly 10GB"


def test_errors_are_returned_as_data_not_raised():
    assert "unknown tool" in execute(call("delete_everything"))
    assert "bad arguments" in execute(call("check_outage", town="Tehran"))
    bad_json = {"id": "c1", "type": "function", "function": {"name": "check_outage", "arguments": "{city:"}}
    assert "bad arguments" in execute(bad_json)
    assert "no package" in execute(call("buy_package", package_id="X99"))


def test_buying_spends_the_balance():
    result = json.loads(execute(call("buy_package", package_id="W10")))
    assert result["balance_toman"] == 120000 - 45000
    assert accounts.me()["balance_toman"] == 75000  # saved, so my_account sees it too


def test_not_enough_balance_is_an_error():
    accounts.PHONE = "09120000001"  # Sara has 85,000 toman
    assert "not enough balance" in execute(call("buy_package", package_id="M50"))
