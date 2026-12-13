"""Every step the visualizer can show: title, example input, diagram and code files.

A diagram node lights up when the function named in `fn` runs (any file in
agent/, coder/ or evals/). The model call, llm.chat(), lights up the node "chat".

Positions are grid units (x to the right, y down). Edges are
(from, to, decided_by, label); decided_by is "code" or "model".

`views` maps a function name to how its return value is drawn in the Data
panel: eval (a row of the eval table) or summary (compaction).
`run` names the function in scenarios.py that runs the step.
"""

MODULES = [
    ("The basics", ["api_call", "one_tool"]),
    ("The agent", ["agent_loop", "approval"]),
    ("Knowledge and memory", ["rag", "memory", "compaction"]),
    ("Is it good?", ["evals"]),
    ("Project 2", ["coder"]),
]


def node(id, label, kind, x, y, fn=None):
    return {"id": id, "label": label, "kind": kind, "x": x, "y": y, "match": {"fn": fn or id}}


def llm(x, y, label="LLM"):
    return node("chat", label, "llm", x, y)


def tool(id, x, y):
    return node(id, f"{id}()", "tool", x, y)


def code(id, label, x, y):
    return node(id, label, "code", x, y)


def io(x_in, y_in, x_out, y_out):
    return [{"id": "input", "label": "Input", "kind": "io", "x": x_in, "y": y_in},
            {"id": "output", "label": "Output", "kind": "io", "x": x_out, "y": y_out}]


def loop(agent_id, tools, x0=0.4, gap=1.4, y=2.5):
    """The agent loop node, the model, and a row of tools under them."""
    nodes = [node(agent_id, "Agent loop", "agent", 1.2, 1), llm(2.7, 1, "LLM: think")]
    edges = [("input", agent_id, "code", ""), (agent_id, "chat", "code", "messages"),
             (agent_id, "output", "code", "answer")]
    for i, name in enumerate(tools):
        nodes.append(tool(name, x0 + i * gap, y))
        edges += [("chat", name, "model", "asks" if i == 0 else ""),
                  (name, "chat", "code", "result" if i == 0 else "")]
    return nodes, edges


HAMRAH_TOOLS = ["my_account", "check_outage", "list_packages", "search_help"]
LOOP_NODES, LOOP_EDGES = loop("run_turn", HAMRAH_TOOLS)

STEPS = {
    "api_call": {
        "title": "1 · The API call",
        "decides": "nothing: one answer",
        "summary": "chat_once() adds your message to the list and sends the WHOLE list. "
                   "The model remembers nothing: it knows Sara only because her message is sent again.",
        "example": "What's my name?",
        "hint": "Before your input, the step sends \"My name is Sara\". Watch the Data panel: call 2 carries call 1.",
        "files": ["agent/conversation.py", "agent/llm.py"],
        "run": "api_call",
        "nodes": io(0, 1, 4.0, 1) + [code("chat_once", "chat_once()", 1.3, 1), llm(2.7, 1)],
        "edges": [
            ("input", "chat_once", "code", "your text"),
            ("chat_once", "chat", "code", "all messages"),
            ("chat", "chat_once", "model", "one new message"),
            ("chat_once", "output", "code", "content"),
        ],
    },
    "one_tool": {
        "title": "2 · One tool call",
        "decides": "model asks, code runs",
        "summary": "The model can't run anything. It replies with a request: \"please call check_outage\". "
                   "execute() finds the function in the FUNCTIONS table and runs it.",
        "example": "Is there an outage in Isfahan?",
        "hint": "Try: How much data do I have left? (a different tool)",
        "files": ["agent/tools.py", "agent/llm.py"],
        "run": "one_tool",
        "nodes": io(0, 1, 4.2, 1) + [llm(1.3, 1), code("execute", "execute()", 2.8, 1),
                                     tool("my_account", 1.6, 2.5), tool("check_outage", 2.8, 2.5),
                                     tool("list_packages", 4.0, 2.5)],
        "edges": [
            ("input", "chat", "code", ""),
            ("chat", "execute", "model", "asks for a tool"),
            ("execute", "my_account", "code", ""),
            ("execute", "check_outage", "code", "runs it"),
            ("execute", "list_packages", "code", ""),
            ("execute", "output", "code", "JSON result"),
        ],
    },
    "agent_loop": {
        "title": "3 · The agent loop",
        "decides": "model, every step",
        "summary": "Call the model, run the tools it asks for, add the results, call it again. "
                   "The model ends the loop by asking for no tool.",
        "example": "My internet is very slow. What should I do?",
        "hint": "Logged in as Reza (Shiraz, 0.3 GB left). Three tools, one after another. Try: Is there an outage in Isfahan?",
        "files": ["agent/loop.py", "agent/tools.py", "agent/llm.py"],
        "run": "agent_loop",
        "nodes": io(0, 1, 4.4, 1) + LOOP_NODES,
        "edges": LOOP_EDGES,
    },
    "approval": {
        "title": "4 · A person says yes",
        "decides": "you say yes or no",
        "summary": "The agent offers a package. You say \"yes\" in the chat, and the model asks for buy_package. "
                   "The loop still stops and asks you: the check is in the code, not in the prompt.",
        "example": "yes",
        "hint": "Before your input, the step asks about the slow internet. Answer No first: the model is told.",
        "files": ["agent/loop.py", "agent/tools.py"],
        "run": "approval",
        "nodes": io(0, 1, 4.9, 1) + [
            node("run_turn", "Agent loop", "agent", 1.2, 1), llm(2.7, 1, "LLM: think"),
            tool("my_account", 0.2, 2.6), tool("check_outage", 1.55, 2.6), tool("list_packages", 2.9, 2.6),
            node("ask_user", "You: allow?", "human", 4.4, 2.2), tool("buy_package", 4.4, 3.6),
        ],
        "edges": [
            ("input", "run_turn", "code", ""), ("run_turn", "chat", "code", "messages"),
            ("chat", "my_account", "model", ""), ("my_account", "chat", "code", ""),
            ("chat", "check_outage", "model", ""), ("check_outage", "chat", "code", ""),
            ("chat", "list_packages", "model", ""), ("list_packages", "chat", "code", ""),
            ("chat", "ask_user", "model", "buy?"),
            ("ask_user", "buy_package", "code", "yes"),
            ("ask_user", "chat", "code", "no"),
            ("buy_package", "chat", "code", ""),
            ("run_turn", "output", "code", "answer"),
        ],
    },
    "rag": {
        "title": "5 · Search first (RAG)",
        "decides": "find it, then answer",
        "summary": "search_help() calls search(): every help article gets a score for matching words. "
                   "The best article goes back to the model, and the answer names its source.",
        "example": "How do I turn on roaming?",
        "hint": "Try: کد PUK سیم‌کارتم را ندارم · How do I fly to the moon? (nothing matches)",
        "files": ["agent/rag.py", "agent/tools.py", "agent/loop.py"],
        "run": "agent_loop",
        "nodes": io(0, 1, 4.4, 1) + [
            node("run_turn", "Agent loop", "agent", 1.2, 1), llm(2.7, 1, "LLM: think"),
            tool("search_help", 1.2, 2.5), code("search", "search()", 2.7, 2.5), code("words", "words()", 4.0, 2.5),
        ],
        "edges": [
            ("input", "run_turn", "code", ""), ("run_turn", "chat", "code", "messages"),
            ("chat", "search_help", "model", "asks"), ("search_help", "chat", "code", "article + source"),
            ("search_help", "search", "code", "query"), ("search", "words", "code", "normalize"),
            ("run_turn", "output", "code", "answer"),
        ],
    },
    "memory": {
        "title": "6 · Long-term memory",
        "decides": "saved to a file",
        "summary": "remember() saves a fact for this customer. The next conversation starts with load(), "
                   "and system_prompt() puts the facts into the system message.",
        "example": "Remember that I prefer weekly packages",
        "hint": "Watch the system message at the end: the fact is in it. Memory belongs to one customer.",
        "files": ["agent/memory.py", "agent/prompting.py", "agent/tools.py"],
        "run": "memory",
        "nodes": io(0, 1, 5.4, 1) + [
            code("load", "load()", 1.2, 1), code("system_prompt", "system_prompt()", 2.6, 1),
            node("run_turn", "Agent loop", "agent", 4.0, 1), llm(4.0, 2.4, "LLM: think"),
            tool("remember", 2.6, 2.4), code("save", "save()", 1.2, 2.4),
        ],
        "edges": [
            ("input", "load", "code", ""), ("load", "system_prompt", "code", "facts"),
            ("system_prompt", "run_turn", "code", "prompt"),
            ("run_turn", "chat", "code", ""), ("chat", "remember", "model", "asks"),
            ("remember", "save", "code", "write file"), ("remember", "chat", "code", ""),
            ("run_turn", "load", "code", "next conversation"),
            ("system_prompt", "output", "code", "new system message"),
        ],
    },
    "compaction": {
        "title": "7 · Compaction",
        "decides": "summarize the old part",
        "summary": "Four questions make the list long. compact() asks the model for a summary of the old "
                   "messages, keeps the last few, and the conversation goes on.",
        "example": "How much data do I have left?",
        "hint": "Budget: 400 tokens. Watch the Data panel: the list before and after.",
        "files": ["agent/compaction.py", "agent/loop.py"],
        "run": "compaction",
        "nodes": io(0, 1, 4.6, 1) + [
            node("run_turn", "Agent loop", "agent", 1.2, 1), llm(2.9, 2.5, "LLM"),
            code("compact", "compact()", 2.9, 1),
            tool("my_account", 0.6, 2.5), tool("check_outage", 1.75, 2.5),
        ],
        "edges": [
            ("input", "run_turn", "code", ""), ("run_turn", "chat", "code", ""),
            ("chat", "my_account", "model", ""), ("my_account", "chat", "code", ""),
            ("chat", "check_outage", "model", ""), ("check_outage", "chat", "code", ""),
            ("run_turn", "compact", "code", "too long"), ("compact", "chat", "code", "summarize"),
            ("compact", "run_turn", "code", "shorter list"),
            ("run_turn", "output", "code", "answer"),
        ],
        "views": {"compact": "summary"},
    },
    "evals": {
        "title": "8 · Evals",
        "decides": "a score, not a feeling",
        "summary": "run_case() runs the agent on one case. check() tests properties: the right tool, "
                   "the right arguments, no forbidden tool, the fact in the answer.",
        "example": "all",
        "hint": "Type a case id like e03 to run one case. Then switch to the real model and compare.",
        "files": ["evals/run.py", "evals/cases.jsonl"],
        "run": "evals",
        "nodes": io(0, 1, 4.4, 1) + [
            code("run_case", "run_case()", 1.2, 1), code("check", "check()", 2.9, 1),
            node("run_turn", "Agent loop", "agent", 1.2, 2.4), llm(2.9, 2.4, "LLM: think"),
        ],
        "edges": [
            ("input", "run_case", "code", "each case"), ("run_case", "run_turn", "code", ""),
            ("run_turn", "chat", "code", ""), ("run_case", "check", "code", "score it"),
            ("check", "run_case", "code", "next case"), ("check", "output", "code", "score"),
        ],
        "views": {"check": "eval"},
    },
    "coder": {
        "title": "9 · A coding agent",
        "decides": "same loop, other tools",
        "summary": "The same loop with file tools and run_tests. It works on a fresh copy of "
                   "coder/example_project/ and asks you before it writes a file.",
        "example": "Fix the failing test.",
        "hint": "The fake model only knows this one bug. With the real model, try: Add a test for an empty cart.",
        "files": ["coder/agent.py", "coder/tools.py", "coder/example_project/cart.py"],
        "run": "coder",
        "nodes": io(0, 1, 4.9, 1) + [
            node("run_task", "Agent loop", "agent", 1.2, 1), llm(2.8, 1, "LLM: think"),
            tool("run_tests", 0.2, 2.6), tool("search_code", 1.55, 2.6), tool("read_file", 2.9, 2.6),
            node("ask_user", "You: allow?", "human", 4.4, 2.2), tool("write_file", 4.4, 3.6),
        ],
        "edges": [
            ("input", "run_task", "code", ""), ("run_task", "chat", "code", "messages"),
            ("chat", "run_tests", "model", ""), ("run_tests", "chat", "code", ""),
            ("chat", "search_code", "model", ""), ("search_code", "chat", "code", ""),
            ("chat", "read_file", "model", ""), ("read_file", "chat", "code", ""),
            ("chat", "ask_user", "model", "write?"),
            ("ask_user", "write_file", "code", "yes"), ("ask_user", "chat", "code", "no"),
            ("write_file", "chat", "code", ""),
            ("run_task", "output", "code", "answer"),
        ],
    },
}
