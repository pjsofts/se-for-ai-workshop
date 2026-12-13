# Rules for coding agents (and humans) in this repo

## Commands
- Install: `uv sync`
- Tests: `uv run pytest` (must pass before any change is done)
- Run the API: `uv run fastapi dev app/api.py`
- Golden set (real model): `LLM_PROVIDER=openai uv run python evals/run.py`

## Architecture rules
- Only `app/llm/` may import a provider SDK (`openai`, ...). The service layer gets an `llm` object.
- Prompts live in `app/prompts/` as versioned files. Never edit a released prompt version:
  copy it to the next version (`triage.v2.md`) and switch the `PROMPT` constant.
- Every model output is validated against a Pydantic schema in `app/schemas.py`.
- Business rules (limits, permissions) live in code, never only in a prompt.
- Configuration comes from the environment (`app/config.py`). No keys in code, prompts or tests.

## How to work
- Small diffs: one feature per change.
- Add or update a test for every behaviour change.
- Never delete or weaken an existing test to make a change pass. If a test seems wrong, stop and say so.
- When you change a schema, check the prompt and `evals/golden.jsonl` too.
