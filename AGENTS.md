# Rules for coding agents (and people) in this repo

- Setup: `pip install -e ".[dev]"`. Setup check: `pytest`. A mission's check: `pytest tests/missions/test_mN_*.py`. Everything: `pytest tests`.
- Evals: `python evals/run.py` (add `LLM_PROVIDER=openai` for a real model). Report the score before and after a change.
- Only `agent/llm.py` talks to a model provider (the coding agent in `coder/` uses it too).
- Plain functions, lists and dicts: no classes in the agent code, it is read by beginners.
- Tools are plain functions in `agent/tools.py` (and `coder/tools.py`), each with a schema. Tools that change something need approval (`NEEDS_APPROVAL`).
- The starter is made from the solution by `scripts/make_starter.py` (on the `missions` branch). Keep the `# MISSION` comments in sync with the tests.
- Prompts live in `prompts/` as versioned files. Don't edit a released version: copy it to the next one.
- Never delete or weaken a test or an eval case to make a change pass.
- No keys in code, prompts or tests: configuration comes from the environment.
