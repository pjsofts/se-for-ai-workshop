"""Mission 1: the messages array.

The model is stateless. Every call sends the WHOLE conversation again:
    [system, user, assistant, user, assistant, ...]
This list is the agent's state, and it lives in YOUR code.
"""

from agent.llm import LLM
from agent.prompting import system_prompt


class Conversation:
    def __init__(self, system: str | None = None):
        self.messages: list[dict] = [{"role": "system", "content": system or system_prompt()}]

    def add(self, message: dict) -> None:
        self.messages.append(message)


def chat_once(conv: Conversation, llm: LLM, text: str) -> str:
    """One plain chat turn, no tools: append the user's message, send the
    whole array, append the model's reply, return its text."""
    conv.add({"role": "user", "content": text})
    reply = llm.chat(conv.messages)
    conv.add(reply)
    return reply["content"]
