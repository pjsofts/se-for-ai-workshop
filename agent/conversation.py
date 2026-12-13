"""Mission 1: the messages array.

The model is stateless. Every call sends the WHOLE conversation again:

    [system, user, assistant, user, assistant, ...]

This list is the agent's memory for one conversation, and it lives in OUR code.
"""

from agent import llm


def chat_once(messages: list[dict], user_text: str) -> str:
    """One chat turn, no tools: add the user's message, send everything, keep the reply."""
    messages.append({"role": "user", "content": user_text})
    reply = llm.chat(messages)
    messages.append(reply)
    return reply["content"]
