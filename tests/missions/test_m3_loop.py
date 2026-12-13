"""Mission 3: python -m pytest tests/missions/test_m3_loop.py"""

import json

from agent.conversation import Conversation
from agent.llm import FakeLLM
from agent.loop import run_turn

quiet = dict(log=lambda *a: None)


def test_the_loop_calls_a_tool_then_answers():
    conv = Conversation(system="test")
    answer = run_turn(conv, FakeLLM(), "بسته من چیست؟ 09120000001", approve=lambda n, a: True, **quiet)
    roles = [m["role"] for m in conv.messages]
    assert roles == ["system", "user", "assistant", "tool", "assistant"]
    assert "Monthly 50GB" in answer


class AlwaysCallsATool:
    def chat(self, messages, tools=None):
        return {"role": "assistant", "content": None, "tool_calls": [
            {"id": f"c{len(messages)}", "type": "function",
             "function": {"name": "check_outage", "arguments": json.dumps({"city": "Tehran"})}}]}


def test_step_limit_stops_a_runaway_agent():
    conv = Conversation(system="test")
    answer = run_turn(conv, AlwaysCallsATool(), "hi", max_steps=3, approve=lambda n, a: True, **quiet)
    assert "stopped after 3 steps" in answer


def test_denied_approval_is_an_observation_not_a_crash():
    conv = Conversation(system="test")
    run_turn(conv, FakeLLM(), "شکایت دارم، شماره 09120000002", approve=lambda n, a: False, **quiet)
    tool_results = [m["content"] for m in conv.messages if m["role"] == "tool"]
    assert any("denied" in r for r in tool_results)
