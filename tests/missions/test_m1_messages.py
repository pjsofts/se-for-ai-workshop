"""Mission 1: pytest tests/missions/test_m1_messages.py"""

from agent import config
from agent.conversation import chat_once
from agent.llm import reply_message, request_body

TOOL = {"type": "function", "function": {"name": "my_account", "parameters": {"type": "object", "properties": {}}}}

# What a real API sends back (shortened). The answer is inside choices[0].message.
RESPONSE = {
    "id": "chatcmpl-123",
    "object": "chat.completion",
    "model": "gpt-4o-mini",
    "choices": [{"index": 0, "finish_reason": "stop",
                 "message": {"role": "assistant", "content": "Hi Sara!", "refusal": None}}],
    "usage": {"prompt_tokens": 25, "completion_tokens": 3, "total_tokens": 28},
}


def test_the_request_holds_the_whole_conversation():
    messages = [{"role": "system", "content": "Be short."}, {"role": "user", "content": "Hi"}]
    body = request_body(messages)
    assert body["model"] == config.MODEL
    assert body["messages"] == messages
    assert "tools" not in body
    assert request_body(messages, [TOOL])["tools"] == [TOOL]


def test_the_reply_is_taken_out_of_the_json():
    assert reply_message(RESPONSE) == {"role": "assistant", "content": "Hi Sara!"}


def test_tool_calls_are_kept():
    call = {"id": "call_1", "type": "function", "function": {"name": "my_account", "arguments": "{}"}}
    response = {"choices": [{"message": {"role": "assistant", "content": None, "tool_calls": [call]}}]}
    assert reply_message(response) == {"role": "assistant", "content": None, "tool_calls": [call]}


def test_chat_once_adds_the_user_message_and_the_reply():
    messages = [{"role": "system", "content": "test"}]
    answer = chat_once(messages, "سلام")
    assert [m["role"] for m in messages] == ["system", "user", "assistant"]
    assert answer == messages[-1]["content"]


def test_the_model_only_knows_what_is_in_the_array():
    messages = [{"role": "system", "content": "test"}]
    chat_once(messages, "My name is Sara")
    assert "Sara" in chat_once(messages, "What's my name?")

    new_messages = [{"role": "system", "content": "test"}]  # a new array: no history
    assert "Sara" not in chat_once(new_messages, "What's my name?")
