"""Mission 3: the agent loop.

An agent is a loop around the API call:

    send the messages  ->  the model replies
      the reply asks for tools?  run them, add the results, go around again
      the reply is plain text?   that is the answer: stop

Two rules keep it safe: a step limit, and a person's yes before any tool
that changes something.
"""

import json

from agent import llm, tools


def ask_user(name: str, arguments: str) -> bool:
    """Ask the person at the keyboard. The model cannot answer this question."""
    answer = input(f"  The agent wants to run {name}({arguments[:300]}). Allow? [y/N] ")
    return answer.strip().lower() in ("y", "yes", "بله")


def run_tool(call: dict, approve) -> str:
    """Run one tool call, but ask first if the tool changes something."""
    # MISSION 3a (4 lines):
    #   name in tools.NEEDS_APPROVAL and approve(name, call["function"]["arguments"]) is False
    #       -> return json.dumps({"denied": "the customer did not allow this"})
    #   otherwise -> return tools.execute(call)
    raise NotImplementedError("mission 3: run_tool")


def run_turn(messages: list[dict], user_text: str, approve=ask_user,
             max_steps: int = 6, show_tools: bool = True) -> str:
    """One turn of the agent: keep calling the model until it answers."""
    # MISSION 3b (about 12 lines):
    #   add the user's message to messages
    #   for step in range(max_steps):
    #       reply = llm.chat(messages, tools.TOOLS); add it to messages
    #       no reply.get("tool_calls")?  -> return reply["content"]     (the answer)
    #       for each call in reply["tool_calls"]:
    #           result = run_tool(call, approve)
    #           if show_tools: print the tool's name, its arguments and the result, to watch the agent work
    #           add {"role": "tool", "tool_call_id": call["id"], "content": result}
    #   after the loop -> return f"(stopped after {max_steps} steps without an answer)"
    raise NotImplementedError("mission 3: run_turn")
