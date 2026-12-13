# Project 2: a mini coding agent

The same agent loop as My Hamrah assistant, with different tools. That is the whole point:
**the loop doesn't care what the tools do.**

```bash
python -m coder              # fixes the bug in a fresh copy of coder/example_project/
python -m coder path/to/dir  # works on your own project (it asks before every change)
```

| Tool | What it does | Needs your yes? |
|---|---|---|
| `list_files` | lists the project's files | no |
| `read_file` | reads one file | no |
| `search_code` | finds the lines that contain a text, like grep | no |
| `write_file` | replaces a file with new content | **yes** |
| `run_tests` | runs pytest and returns pass or fail with the output | no |

Every path goes through `inside_workspace()`, so the agent can't read or write outside the project
folder, even if the model asks for `../../.ssh/id_rsa`. That is the same rule as My Hamrah: the model
chooses *what* to do, your code decides *what it is allowed* to do.

The fake model only knows the demo bug (the discount in `cart.py`). Use a real model
(`LLM_PROVIDER=openai` in `.env`, after mission 1) to give it your own tasks.

Check it: `pytest tests/coder`

## Your turn: make it better

1. **Evals.** Write three small buggy projects, each with a failing test. The eval passes if the tests
   pass after the agent's run. Count the tool calls and tokens too.
2. **Memory.** Read a `NOTES.md` from the project into the system prompt, and add a tool that appends
   to it (like the AGENTS.md file real coding agents read).
3. **Compaction.** Long tasks overflow the context window. Use `agent/compaction.py` between tasks.
4. **A new tool.** Add `run_command` for any shell command. It must need approval. What else should
   it refuse? (Week 10 covers sandboxes.)
5. **Smaller edits.** `write_file` sends the whole file. Add `replace_text(path, old, new)` that changes
   one exact piece, and fails if `old` is not found exactly once.
