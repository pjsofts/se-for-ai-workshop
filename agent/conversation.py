"""Mission 1: the messages array.

The model is stateless. Every call sends the WHOLE conversation again:

    [system, user, assistant, user, assistant, ...]

This list is the agent's memory for one conversation, and it lives in OUR code.
"""

from agent import llm


def chat_once(messages: list[dict], user_text: str) -> str:
    """One chat turn, no tools: add the user's message, send everything, keep the reply."""
    # MISSION 1c (4 lines):
    #   1. add {"role": "user", "content": user_text} to messages
    #   2. reply = llm.chat(messages)
    #   3. add the reply to messages
    #   4. return the reply's "content"
    raise NotImplementedError("mission 1: chat_once")
