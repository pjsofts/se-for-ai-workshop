"""Mission 5: python -m pytest tests/missions/test_m5_memory.py"""

from agent import memory
from agent.compaction import MARKER, compact
from agent.llm import FakeLLM, estimate_tokens


def test_memory_survives_a_new_conversation():
    memory.save("prefers English")
    memory.save("prefers English")  # no duplicates
    assert memory.load() == ["prefers English"]


def long_conversation(turns=20):
    msgs = [{"role": "system", "content": "You are a support agent."}]
    for i in range(turns):
        msgs.append({"role": "user", "content": f"question {i}: my internet is slow in Tehran, please check " * 3})
        msgs.append({"role": "assistant", "content": f"answer {i}: let me check that for you " * 3})
    return msgs


def test_compaction_shrinks_and_keeps_recent_turns():
    msgs = long_conversation()
    out = compact(msgs, FakeLLM(), budget=300, keep_last=4)
    assert estimate_tokens(out) < estimate_tokens(msgs)
    assert out[-4:] == msgs[-4:]
    assert MARKER in out[0]["content"]
    assert out[1]["role"] == "user"  # never starts the tail with a tool result


def test_small_conversations_are_left_alone():
    msgs = long_conversation(1)
    assert compact(msgs, FakeLLM(), budget=10_000) is msgs
