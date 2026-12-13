# Principles of Software Engineering for AI: workshop repo

Starter repository for the in-person workshop of the Hamrah Academy AI Engineering Bootcamp (week 1).

One app all day: a **support-ticket triage service** for a mobile operator. The model is treated as what it is: an unreliable, slow, expensive, non-deterministic remote dependency, wrapped in ordinary software engineering. Keep this repo: later weeks add RAG, agents, tools, guardrails, evals and deployment to it, and your final project can grow from it.

## Setup (please do this before the workshop)

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone and install:
   ```bash
   git clone https://github.com/pjsofts/se-for-ai-workshop.git
   cd se-for-ai-workshop
   uv sync
   cp .env.example .env
   uv run pytest
   ```
   Three tests should pass. That is all you need: by default the repo uses a **fake provider**, with no API key and no internet.
3. Optional, for a real model: in `.env` set `LLM_PROVIDER=openai`, plus `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` for any OpenAI-compatible API (OpenAI, OpenRouter, a local gateway, Ollama at `http://localhost:11434/v1`...).

## Providers

| `LLM_PROVIDER` | What it is |
|---|---|
| `fake` | A keyword classifier that answers like a model. Deterministic, offline. The default. |
| `openai` | Any OpenAI-compatible API, chosen with `LLM_BASE_URL`. |
| `chaos` | Wraps `fake` (or `openai` with `CHAOS_INNER=openai`) and fails on purpose: errors, slow calls, broken JSON. Seeded. |

## Layout

```
app/
  api.py              FastAPI routes
  service.py          domain logic (triage)
  schemas.py          Pydantic contracts
  config.py           everything from the environment
  prompting.py        loads versioned prompt files
  llm/client.py       the gateway: the only code that talks to a provider
  llm/providers.py    openai-compatible, fake, chaos
  llm/errors.py       the failures the gateway handles
  prompts/            triage.v1.md, ...
data/tickets.jsonl    10 sample tickets, Persian and English
scripts/              run_tickets.py, nondeterminism.py, load.py
tests/                fast tests, no network
evals/golden.jsonl    10 cases with expected properties
docs/design.md        your project's design-doc template
AGENTS.md             rules for coding agents working in this repo
demo.py               the naive 10-line version from the opening
```

## Exercises and checkpoints

`main` is the starting point. Each block's solution is a git tag. If you fall behind, jump to the checkpoint and keep going:

```bash
git stash            # keep your own work aside, if you have any
git switch -c catch-up step-2
```

| Tag | Block | What it adds | Check it |
|---|---|---|---|
| `step-1` | 1. The model call as a contract | `Ticket` schema, `triage()` with validation and one repair | `uv run python scripts/run_tickets.py` |
| `step-2` | 2. Architecture | API with request ids, idempotency keys, stored results, clear failures | `uv run fastapi dev app/api.py` |
| `step-3` | 3. Reliability & observability | Timeouts, retries with jitter, fallback model, input budget, cache, a log line per call | `LLM_PROVIDER=chaos uv run python scripts/load.py --requests 50` |
| `step-4` | 4. Testing & engineering with AI | Tests with a fake LLM, the golden-set runner, and a `language` field added test-first | `uv run pytest` |

Try the API:

```bash
uv run fastapi dev app/api.py
curl -X POST localhost:8000/triage -H 'content-type: application/json' \
  -d '{"text": "My SIM card stopped working this morning"}'
```

## The six principles

1. The model is a dependency, not the system. Put it behind an interface you own.
2. Contracts at the boundary: typed input, validated output.
3. The LLM proposes, code decides.
4. Use the least autonomy that works: single call, then workflow, then agent.
5. Design for failure: timeouts, fallbacks, budgets, wrong answers.
6. If you can't test it or see it, you can't change it.
