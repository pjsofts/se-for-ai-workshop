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
    conv.add({"role": "user", "content": text})

    for step in range(max_steps):
        if budget:
            try:
                conv.messages = compaction.compact(conv.messages, llm, budget=budget)
            except NotImplementedError:
                pass  # compaction arrives in mission 5

        reply = llm.chat(conv.messages, tools=SCHEMAS)
        conv.add(reply)

        calls = reply.get("tool_calls")
        if not calls:
            return reply["content"]

        for call in calls:
            name, args = call["function"]["name"], call["function"]["arguments"]
            log(f"  [step {step + 1}] tool: {name}({args})")
            if name in NEEDS_APPROVAL and not approve(name, args):
                result = '{"denied": "the user did not approve this action"}'
            else:
                result = execute(call)
            log(f"  [step {step + 1}] result: {result[:160]}")
            # Every tool call must get exactly one answer, matched by its id.
            conv.add({"role": "tool", "tool_call_id": call["id"], "content": result})

    return f"(stopped after {max_steps} steps without a final answer)"
