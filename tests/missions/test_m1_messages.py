"""Mission 1: python -m pytest tests/missions/test_m1_messages.py"""

from agent.conversation import Conversation, chat_once
from agent.llm import FakeLLM


def test_chat_once_appends_user_and_assistant():
    conv = Conversation(system="test")
    answer = chat_once(conv, FakeLLM(), "سلام")
    assert [m["role"] for m in conv.messages] == ["system", "user", "assistant"]
    assert answer == conv.messages[-1]["content"]


def test_the_model_only_knows_what_is_in_the_array():
    llm = FakeLLM()
    conv = Conversation(system="test")
    chat_once(conv, llm, "My name is Sara")
    assert "Sara" in chat_once(conv, llm, "What's my name")

    fresh = Conversation(system="test")  # a new array: no history
    assert "Sara" not in chat_once(fresh, llm, "What's my name")
