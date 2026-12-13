"""Mission 3: pytest tests/missions/test_m3_loop.py"""

import json

from agent import accounts, llm
from agent.loop import run_turn


def yes(name, arguments):
    return True


def no(name, arguments):
    return False


def new_chat():
    return [{"role": "system", "content": "test"}]


def test_the_loop_runs_tools_until_it_has_an_answer():
    messages = new_chat()
    answer = run_turn(messages, "My internet is very slow. What should I do?", approve=yes)
    roles = [m["role"] for m in messages]
    assert roles == ["system", "user", "assistant", "tool", "assistant", "tool", "assistant", "tool", "assistant"]
    assert "W10" in answer  # no outage in Shiraz, data almost finished: it offers a package


def test_every_tool_call_gets_one_result_with_its_id():
    messages = new_chat()
    run_turn(messages, "My internet is very slow. What should I do?", approve=yes)
    asked = [c["id"] for m in messages for c in m.get("tool_calls") or []]
    answered = [m["tool_call_id"] for m in messages if m["role"] == "tool"]
    assert asked == answered


def test_buying_waits_for_the_customers_yes():
    messages = new_chat()
    run_turn(messages, "My internet is very slow. What should I do?", approve=yes)
    run_turn(messages, "yes", approve=no)
    assert any("denied" in m["content"] for m in messages if m["role"] == "tool")
    assert accounts.me()["balance_toman"] == 120000  # nothing was spent


def test_yes_buys_the_offered_package():
    messages = new_chat()
    run_turn(messages, "My internet is very slow. What should I do?", approve=yes)
    run_turn(messages, "yes", approve=yes)
    assert accounts.me()["balance_toman"] == 75000


def always_asks_for_a_tool(messages, tools=None):
    call = {"id": f"c{len(messages)}", "type": "function",
            "function": {"name": "check_outage", "arguments": json.dumps({"city": "Tehran"})}}
    return {"role": "assistant", "content": None, "tool_calls": [call]}


def test_step_limit_stops_a_runaway_agent(monkeypatch):
    monkeypatch.setattr(llm, "chat", always_asks_for_a_tool)
    answer = run_turn(new_chat(), "hi", max_steps=3, approve=yes)
    assert "stopped after 3 steps" in answer
