"""Mission 3: the agent loop.

An agent is a while-loop around the API call:

    send messages -> model replies
      reply asks for tools?  run them, append the results, go round again
      reply is plain text?   that's the answer, stop

Plus the two rules that make it safe: a step limit, and a person's
approval before any tool that changes something.
"""

from collections.abc import Callable

from agent import compaction
from agent.conversation import Conversation
from agent.llm import LLM
from agent.tools import NEEDS_APPROVAL, SCHEMAS, execute

Approve = Callable[[str, str], bool]  # (tool name, arguments) -> yes/no


def ask_in_terminal(name: str, arguments: str) -> bool:
    return input(f"  Allow {name}({arguments})? [y/N] ").strip().lower() == "y"


def run_turn(conv: Conversation, llm: LLM, text: str, *, approve: Approve = ask_in_terminal,
             max_steps: int = 6, budget: int | None = None, log=print) -> str:
    # MISSION 3: the agent loop.
    #   add the user's message to conv
    #   repeat at most max_steps times:
    #     (mission 5) if budget: compact the messages
    #     reply = llm.chat(conv.messages, tools=SCHEMAS); add it to conv
    #     no reply["tool_calls"]?  -> return reply["content"]   (the answer)
    #     for each call in reply["tool_calls"]:
    #       name in NEEDS_APPROVAL and approve(name, args) is False -> result = '{"denied": "..."}'
    #       otherwise result = execute(call)
    #       log(...) the call and the result, so you can watch the agent think
    #       add {"role": "tool", "tool_call_id": call["id"], "content": result}
    #   out of steps -> return "(stopped after N steps without a final answer)"
    raise NotImplementedError("mission 3: run_turn")
