"""Mission 5: pytest tests/missions/test_m5_memory.py"""

from agent import memory
from agent.compaction import MARKER, compact
from agent.llm import estimate_tokens
from agent.prompting import system_prompt


def test_memory_survives_a_new_conversation():
    memory.save("09120000002", "prefers weekly packages")
    memory.save("09120000002", "prefers weekly packages")  # no duplicates
    assert memory.load("09120000002") == ["prefers weekly packages"]


def test_each_customer_has_their_own_memory():
    memory.save("09120000002", "prefers weekly packages")
    assert memory.load("09120000001") == []


def test_remembered_facts_go_into_the_system_prompt():
    prompt = system_prompt({"name": "Reza"}, ["prefers weekly packages"])
    assert "Reza" in prompt and "prefers weekly packages" in prompt


def long_conversation(turns=20):
    messages = [{"role": "system", "content": "You are a support agent."}]
    for i in range(turns):
        messages.append({"role": "user", "content": f"question {i}: my internet is slow in Tehran, please check " * 3})
        messages.append({"role": "assistant", "content": f"answer {i}: let me check that for you " * 3})
    return messages


def test_compaction_shrinks_and_keeps_recent_turns():
    messages = long_conversation()
    shorter = compact(messages, budget=300, keep_last=4)
    assert estimate_tokens(shorter) < estimate_tokens(messages)
    assert shorter[-4:] == messages[-4:]
    assert MARKER in shorter[0]["content"]
    assert shorter[1]["role"] == "user"  # the kept part never starts with a tool result


def test_small_conversations_are_left_alone():
    messages = long_conversation(1)
    assert compact(messages, budget=10_000) is messages
