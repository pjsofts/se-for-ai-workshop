# Rules for coding agents (and people) in this repo

- Setup: `pip install -e ".[dev]"`. Setup check: `pytest`. A mission's check: `pytest tests/missions/test_mN_*.py`.
- Evals: `python evals/run.py` (add `LLM_PROVIDER=openai` for a real model). Report the score before and after a change.
- Only `agent/llm.py` talks to a model provider.
- Tools are plain functions in `agent/tools.py`, each with a schema. Tools that change something need approval (`NEEDS_APPROVAL`).
- Prompts live in `prompts/` as versioned files. Don't edit a released version: copy it to the next one.
- Never delete or weaken a test or an eval case to make a change pass.
- No keys in code, prompts or tests: configuration comes from the environment.
