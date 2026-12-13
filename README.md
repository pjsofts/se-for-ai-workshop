# Build an AI agent from scratch: the software engineering under every AI framework

Workshop repo for **Principles of Software Engineering for AI** (Hamrah Academy AI Engineering Bootcamp, week 1).

In teams, you build a support agent for a (fictional) mobile operator in plain Python, with no framework. Every AI concept is an ordinary software-engineering idea:

| Mission | Concept | The engineering idea | You write |
|---|---|---|---|
| 1 | API call, messages array | State: the model remembers nothing, your code does | `agent/conversation.py` |
| 2 | Tools | Functions plus an interface contract (JSON schema) | `agent/tools.py` |
| 3 | Agent loop | Control flow: a loop, a stop rule, a step limit, approval | `agent/loop.py` |
| 4 | RAG | Search and indexing | `agent/rag.py` |
| 5 | Memory, compaction | Storage, and a limited resource (the context window) | `agent/memory.py`, `agent/compaction.py` |
| 6 | Evals | Testing something that isn't deterministic | `evals/run.py` |

Only Python is needed. No git, no Docker, no API key: by default a **fake model** answers, offline, and even asks for tools like a real one.

## Setup (before the workshop)

1. Install Python 3.11 or newer, and VS Code.
2. Download the project: on this page, green **Code** button, **Download ZIP**, then unzip it.
3. In a terminal, inside the project folder:
   ```bash
   python -m venv .venv
   # Windows:      .venv\Scripts\activate
   # macOS/Linux:  source .venv/bin/activate
   pip install -e ".[dev]"
   pytest
   ```
   You should see `3 passed`. That's it.
4. Optional, for a real model: copy `.env.example` to `.env` and set `LLM_PROVIDER=openai`, `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` (any OpenAI-compatible API).

## Running

```bash
python chat.py              # talk to your agent (try /messages, /tokens, /forget)
python chat.py --simple     # plain chat, no tools (mission 1)
python scripts/raw_call.py  # see what an API call really is: the HTTP request and response
python evals/run.py         # the scoreboard (mission 6)
```

Each mission has its own check, for example `pytest tests/missions/test_m2_tools.py`.

## Checkpoints (no git needed)

Fell behind? Download the finished state of any mission as a ZIP and keep going from there:

| After mission | Download |
|---|---|
| 1 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-1.zip |
| 2 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-2.zip |
| 3 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-3.zip |
| 4 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-4.zip |
| 5 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-5.zip |
| 6 | https://github.com/pjsofts/se-for-ai-workshop/archive/refs/tags/mission-6.zip |

(The earlier "ticket triage" version of this workshop is on the `v1-triage` branch.)

## Layout

```
agent/
  llm.py           the API call: a real OpenAI-compatible model, or the fake one
  conversation.py  the messages array                      (mission 1)
  tools.py         tool functions, schemas, execute()       (mission 2)
  loop.py          the agent loop                           (mission 3)
  rag.py           keyword search over the help articles    (mission 4)
  memory.py        long-term memory in a JSON file          (mission 5)
  compaction.py    summarizing old turns                    (mission 5)
prompts/system.v1.md   the system prompt, versioned like code
data/              fictional customers, outages and Persian help articles
evals/             10 cases and the runner                  (mission 6)
tests/             setup check, and one check per mission
docs/design.md     design-doc template for your own agent
chat.py            the terminal chat
```

---

## راهنمای فارسی

در این کارگاه، به صورت گروهی و با پایتون خالص (بدون Framework) یک Agent پشتیبانی برای یک اپراتور موبایل فرضی می‌سازید. فقط پایتون لازم است؛ git، Docker و کلید API لازم نیست. به‌طور پیش‌فرض یک مدل جعلی بدون اینترنت جواب می‌دهد.

**پیش از کارگاه:**
۱. Python نسخه ۳.۱۱ یا بالاتر و VS Code را نصب کنید.
۲. در همین صفحه دکمه سبز **Code** و بعد **Download ZIP** را بزنید و فایل را از حالت فشرده خارج کنید.
۳. در ترمینال، داخل پوشه پروژه، دستورهای بخش Setup بالا را اجرا کنید. اگر `3 passed` را دیدید، آماده‌اید.

**اگر عقب ماندید:** فایل ZIP مرحله مورد نظر را از جدول Checkpoints بالا دانلود کنید و از همان‌جا ادامه دهید.

داده‌های پوشه `data` (مشترک‌ها، قطعی‌ها و مقاله‌های راهنما) همه ساختگی‌اند و مربوط به هیچ اپراتور واقعی نیستند.
