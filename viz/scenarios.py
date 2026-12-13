"""What each step of the visualizer runs. Short glue around the real code in
agent/, coder/ and evals/: only that code is traced and shown, not this file.

Each function gets the text from the page's Input box and returns the output.
"""

import json
import shutil
from pathlib import Path

from agent import accounts, config, llm, memory, tools
from agent.compaction import compact
from agent.conversation import chat_once
from agent.loop import run_turn
from agent.prompting import system_prompt

ROOT = Path(__file__).resolve().parent.parent


def new_chat() -> list[dict]:
    try:
        facts = memory.load(accounts.PHONE)
    except NotImplementedError:  # before mission 5
        facts = []
    return [{"role": "system", "content": system_prompt(accounts.me(), facts)}]


def api_call(task):
    messages = [{"role": "system", "content": "You are a helpful assistant. Answer briefly."}]
    chat_once(messages, "My name is Sara")
    return chat_once(messages, task)


def one_tool(task):
    messages = [{"role": "system", "content": "You help a customer of a mobile operator."},
                {"role": "user", "content": task}]
    reply = llm.chat(messages, tools.TOOLS)
    calls = reply.get("tool_calls") or []
    if not calls:
        return "(no tool asked) " + (reply["content"] or "")
    return "\n".join(tools.execute(call) for call in calls)


def agent_loop(task):
    return run_turn(new_chat(), task, show_tools=False)


def approval(task):
    messages = new_chat()
    run_turn(messages, "My internet is very slow. What should I do?", show_tools=False)
    return run_turn(messages, task, show_tools=False)


def memory_step(task):
    messages = new_chat()
    answer = run_turn(messages, task, show_tools=False)
    next_conversation = new_chat()
    return answer + "\n\nThe next conversation starts with this system message:\n\n" + next_conversation[0]["content"]


def compaction(task):
    messages = new_chat()
    for question in ["Is there an outage in Tehran?", "Is there an outage in Isfahan?",
                     "Is there an outage in Mashhad?", "What is my plan?"]:
        run_turn(messages, question, approve=lambda name, arguments: False, show_tools=False)
    messages = compact(messages, budget=400, keep_last=4)
    return run_turn(messages, task, show_tools=False)


def evals(task):
    import run as eval_runner  # evals/run.py: on sys.path, see server.py

    lines = eval_runner.CASES.read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    if task.strip() and task.strip() != "all":
        cases = [case for case in cases if case["id"] == task.strip()] or cases
    passed = 0
    for case in cases:
        messages, answer = eval_runner.run_case(case)
        if not eval_runner.check(case, messages, answer):
            passed += 1
    return f"score: {passed}/{len(cases)}"


def coder(task):
    from coder import tools as coder_tools
    from coder.agent import new_conversation, run_task

    workspace = config.RUNTIME / "workspace"
    shutil.rmtree(workspace, ignore_errors=True)
    shutil.copytree(ROOT / "coder" / "example_project", workspace)
    coder_tools.WORKSPACE = workspace
    return run_task(new_conversation(), task, show_tools=False)


RUN = {
    "api_call": api_call,
    "one_tool": one_tool,
    "agent_loop": agent_loop,
    "approval": approval,
    "memory": memory_step,
    "compaction": compaction,
    "evals": evals,
    "coder": coder,
}
