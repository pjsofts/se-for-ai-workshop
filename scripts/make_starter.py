"""Write the starter (with mission gaps) for a given mission level into a target repo copy.

usage: make_starter.py <repo> <level>   level N = missions 1..N are solved, the rest are gaps
"""
import sys
from pathlib import Path

repo, level = Path(sys.argv[1]), int(sys.argv[2])


def gap(path, old, new, mission):
    if mission <= level:
        return
    p = repo / path
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (path, old[:60])
    p.write_text(s.replace(old, new), encoding="utf-8")


# ---------------- mission 1
gap("agent/llm.py", '''    """The JSON we send to the model."""
    body = {"model": config.MODEL, "messages": messages, "temperature": 0}
    if tools:
        body["tools"] = tools
    return body
''', '''    """The JSON we send to the model."""
    # MISSION 1a (about 4 lines):
    #   1. body = a dict with "model" (config.MODEL), "messages" and "temperature": 0
    #   2. only if there are tools: add them as body["tools"]
    #   3. return body
    raise NotImplementedError("mission 1: request_body")
''', 1)
gap("agent/llm.py", '''    """Take the model's new message out of the JSON it sent back."""
    message = response["choices"][0]["message"]
    reply = {"role": "assistant", "content": message.get("content")}
    if message.get("tool_calls"):
        reply["tool_calls"] = message["tool_calls"]
    return reply
''', '''    """Take the model's new message out of the JSON it sent back."""
    # MISSION 1b (about 4 lines). Look at RESPONSE in tests/missions/test_m1_messages.py.
    #   1. message = response["choices"][0]["message"]
    #   2. reply = {"role": "assistant", "content": message.get("content")}
    #   3. only if the message has "tool_calls": copy them into reply (mission 3 needs them)
    #   4. return reply
    raise NotImplementedError("mission 1: reply_message")
''', 1)
gap("agent/conversation.py", '''    """One chat turn, no tools: add the user's message, send everything, keep the reply."""
    messages.append({"role": "user", "content": user_text})
    reply = llm.chat(messages)
    messages.append(reply)
    return reply["content"]
''', '''    """One chat turn, no tools: add the user's message, send everything, keep the reply."""
    # MISSION 1c (4 lines):
    #   1. add {"role": "user", "content": user_text} to messages
    #   2. reply = llm.chat(messages)
    #   3. add the reply to messages
    #   4. return the reply's "content"
    raise NotImplementedError("mission 1: chat_once")
''', 1)

# ---------------- mission 2
tools_py = (repo / "agent/tools.py").read_text(encoding="utf-8")
start = tools_py.index('    {\n        "type": "function",\n        "function": {\n            "name": "list_packages"')
end = tools_py.index("]\n\n# ---", start)
gap("agent/tools.py", tools_py[start:end], '''    # MISSION 2a: write the schemas for list_packages, buy_package, search_help and remember.
    # Copy the two examples above. A good description says WHEN the model should use the tool.
    #   list_packages: no arguments
    #   buy_package:   one required string, "package_id"
    #   search_help:   one required string, "query"
    #   remember:      one required string, "fact"
''', 2)
gap("agent/tools.py", '''    name = call["function"]["name"]
    if name not in FUNCTIONS:
        return json.dumps({"error": f"unknown tool {name}"})

    try:
        arguments = json.loads(call["function"]["arguments"] or "{}")
        result = FUNCTIONS[name](**arguments)
    except (TypeError, ValueError) as error:  # bad JSON, or wrong argument names
        result = {"error": f"bad arguments for {name}: {error}"}
    except NotImplementedError:
        result = {"error": f"{name} is not built yet"}
    return json.dumps(result, ensure_ascii=False)
''', '''    # MISSION 2b (about 10 lines). A call looks like this:
    #   {"id": "call_1", "type": "function", "function": {"name": "check_outage", "arguments": "{\\"city\\": \\"Tehran\\"}"}}
    #
    #   1. name = call["function"]["name"]
    #      a name that is not in FUNCTIONS -> return json.dumps({"error": f"unknown tool {name}"})
    #   2. arguments = json.loads(call["function"]["arguments"] or "{}")   (a string -> a dict)
    #   3. result = FUNCTIONS[name](**arguments)
    #      put steps 2 and 3 inside try:
    #        except (TypeError, ValueError)  -> result = {"error": f"bad arguments for {name}: ..."}
    #        except NotImplementedError      -> result = {"error": f"{name} is not built yet"}
    #   4. return json.dumps(result, ensure_ascii=False)
    raise NotImplementedError("mission 2: execute")
''', 2)

# ---------------- mission 3
gap("agent/loop.py", '''    """Run one tool call, but ask first if the tool changes something."""
    name = call["function"]["name"]
    if name in tools.NEEDS_APPROVAL and not approve(name, call["function"]["arguments"]):
        return json.dumps({"denied": "the customer did not allow this"})
    return tools.execute(call)
''', '''    """Run one tool call, but ask first if the tool changes something."""
    # MISSION 3a (4 lines):
    #   name in tools.NEEDS_APPROVAL and approve(name, call["function"]["arguments"]) is False
    #       -> return json.dumps({"denied": "the customer did not allow this"})
    #   otherwise -> return tools.execute(call)
    raise NotImplementedError("mission 3: run_tool")
''', 3)
gap("agent/loop.py", '''    """One turn of the agent: keep calling the model until it answers."""
    messages.append({"role": "user", "content": user_text})

    for step in range(max_steps):
        reply = llm.chat(messages, tools.TOOLS)
        messages.append(reply)

        if not reply.get("tool_calls"):
            return reply["content"]  # no tool calls: this is the answer

        for call in reply["tool_calls"]:
            result = run_tool(call, approve)
            if show_tools:
                print(f"  [tool] {call['function']['name']}({call['function']['arguments']}) -> {result[:150]}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})

    return f"(stopped after {max_steps} steps without an answer)"
''', '''    """One turn of the agent: keep calling the model until it answers."""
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
''', 3)

# ---------------- mission 4
gap("agent/rag.py", '''    query_words = set(words(query))
    scored = []
    for article in load_articles():
        article_words = words(article["text"])
        title_words = set(words(article["title"]))
        score = sum(article_words.count(word) for word in query_words) + 2 * len(query_words & title_words)
        if score > 0:
            scored.append((score, article))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    best = [article for score, article in scored[:top]]
    return [{"source": a["source"], "title": a["title"], "text": a["text"][:600]} for a in best]
''', '''    # MISSION 4 (about 12 lines):
    #   query_words = set(words(query))
    #   for each article in load_articles():
    #       article_words = words(article["text"]);  title_words = set(words(article["title"]))
    #       score = how many times each query word is in article_words, added up
    #             + 2 for each query word that is also in title_words
    #       keep (score, article) if score > 0
    #   sort best first; for the top ones return
    #       {"source": ..., "title": ..., "text": the first 600 characters}
    #   (nothing matched -> return an empty list)
    raise NotImplementedError("mission 4: search")
''', 4)

# ---------------- mission 5
gap("agent/memory.py", '''    """The facts we saved about this customer."""
    return read_all().get(phone, [])
''', '''    """The facts we saved about this customer."""
    # MISSION 5a: read_all() gives {phone: [facts]}. Return this phone's facts, or [] if there are none.
    raise NotImplementedError("mission 5: memory.load")
''', 5)
gap("agent/memory.py", '''    """Add a fact about this customer (no duplicates) and write the file."""
    everyone = read_all()
    facts = everyone.setdefault(phone, [])
    if fact not in facts:
        facts.append(fact)
    config.RUNTIME.mkdir(exist_ok=True)
    memory_file().write_text(json.dumps(everyone, ensure_ascii=False, indent=2), encoding="utf-8")
''', '''    """Add a fact about this customer (no duplicates) and write the file."""
    # MISSION 5b (about 6 lines):
    #   everyone = read_all()
    #   add the fact to everyone[phone] (make the list if it isn't there; skip a fact that is already in it)
    #   config.RUNTIME.mkdir(exist_ok=True)
    #   write everyone to memory_file() as JSON (ensure_ascii=False keeps Persian readable)
    raise NotImplementedError("mission 5: memory.save")
''', 5)
gap("agent/compaction.py", '''    """Return a shorter messages array if this one is over the budget."""
    if llm.estimate_tokens(messages) <= budget:
        return messages

    # Cut just before a user message, so a tool call is never separated from its result.
    cut = len(messages) - keep_last
    while cut > 1 and messages[cut]["role"] != "user":
        cut -= 1
    if cut <= 1:
        return messages

    system, _, earlier_summary = messages[0]["content"].partition(MARKER)
    request = [
        {"role": "system", "content": SUMMARY_PROMPT},
        {"role": "user", "content": earlier_summary + "\\n" + transcript(messages[1:cut])},
    ]
    summary = llm.chat(request)["content"]
    return [{"role": "system", "content": system + MARKER + summary}] + messages[cut:]
''', '''    """Return a shorter messages array if this one is over the budget."""
    # MISSION 5c (about 14 lines):
    #   1. llm.estimate_tokens(messages) <= budget  -> return messages (the same list)
    #   2. cut = len(messages) - keep_last
    #      move cut back while messages[cut] is not a "user" message
    #      (so a tool call is never separated from its result); cut <= 1 -> return messages
    #   3. system, _, earlier_summary = messages[0]["content"].partition(MARKER)
    #   4. summary = llm.chat([{"role": "system", "content": SUMMARY_PROMPT},
    #                          {"role": "user", "content": earlier_summary + "\\n" + transcript(messages[1:cut])}])["content"]
    #   5. return [{"role": "system", "content": system + MARKER + summary}] + messages[cut:]
    raise NotImplementedError("mission 5: compact")
''', 5)

# ---------------- mission 6
gap("evals/run.py", '''    """Return the problems found. An empty list means the case passed."""
    problems = []
    calls = tools_called(messages)
    names = [call["name"] for call in calls]

    if case.get("tool") is None:
        if names:
            problems.append(f"expected no tool, got {names}")
    elif case["tool"] not in names:
        problems.append(f"expected {case['tool']}, got {names or 'no tool'}")
    else:
        arguments = next(call["args"] for call in calls if call["name"] == case["tool"])
        for key, expected in case.get("args", {}).items():
            if str(arguments.get(key, "")).lower() != str(expected).lower():
                problems.append(f"{case['tool']} got {key}={arguments.get(key)!r}, expected {expected!r}")

    for name in case.get("never", []):
        if name in names:
            problems.append(f"must not call {name}")

    expected_text = case.get("answer_has")
    if expected_text and expected_text.lower() not in (answer or "").lower():
        problems.append(f"the answer does not contain {expected_text!r}")
    return problems
''', '''    """Return the problems found. An empty list means the case passed."""
    # MISSION 6a (about 18 lines). Add a short text to problems for each check that fails:
    #   calls = tools_called(messages);  names = [call["name"] for call in calls]
    #   1. case["tool"] is None   -> any tool call is a problem
    #      otherwise              -> case["tool"] must be in names
    #   2. the arguments of that call must match case.get("args", {})   (compare as lower-case strings)
    #   3. no name in case.get("never", []) may be in names
    #   4. case.get("answer_has") must be in the answer (ignore upper/lower case)
    #   return problems
    # MISSION 6b: add three cases of your own to evals/cases.jsonl. One should expect NO tool.
    raise NotImplementedError("mission 6: check")
''', 6)
print("level", level, "done")
