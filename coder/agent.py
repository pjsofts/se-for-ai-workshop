"""The coding agent: the SAME loop as agent/loop.py. Only the tools and the prompt are different."""

import json

from agent import config, llm
from coder import tools


def new_conversation() -> list[dict]:
    prompt = (config.ROOT / "prompts" / "coder.v1.md").read_text(encoding="utf-8")
    return [{"role": "system", "content": prompt}]


def ask_user(name: str, arguments: str) -> bool:
    """Show the new file to the person at the keyboard, and ask."""
    details = json.loads(arguments or "{}")
    preview = "\n".join("  " + line for line in str(details.get("content", "")).splitlines())
    question = f"\n  The agent wants to run {name} on {details.get('path')}:\n{preview}\n  Allow? [y/N] "
    return input(question).strip().lower() in ("y", "yes")


def run_tool(call: dict, approve) -> str:
    name = call["function"]["name"]
    if name in tools.NEEDS_APPROVAL and not approve(name, call["function"]["arguments"]):
        return json.dumps({"denied": "the user did not allow this"})
    return tools.execute(call)


def run_task(messages: list[dict], task: str, approve=ask_user,
             max_steps: int = 15, show_tools: bool = True) -> str:
    messages.append({"role": "user", "content": task})

    for step in range(max_steps):
        reply = llm.chat(messages, tools.TOOLS)
        messages.append(reply)

        if not reply.get("tool_calls"):
            return reply["content"]

        for call in reply["tool_calls"]:
            result = run_tool(call, approve)
            if show_tools:
                print(f"  [tool] {call['function']['name']} -> {result[:150]}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})

    return f"(stopped after {max_steps} steps without finishing)"
