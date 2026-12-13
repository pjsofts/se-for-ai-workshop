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

You need Python, git, VS Code and an account with an OpenAI-compatible provider (AvalAI or Liara). A **fake model** is built in too, so everything also works offline.

## Setup (before the workshop)

1. Install **Python 3.11+** (python.org; on Windows tick "Add python.exe to PATH"), **Git** (git-scm.com) and **VS Code** with the Python extension.
2. Get the project and create a virtual environment:
   ```bash
   git clone https://github.com/pjsofts/se-for-ai-workshop.git
   cd se-for-ai-workshop
   python -m venv .venv
   # Windows:      .venv\Scripts\activate
   # macOS/Linux:  source .venv/bin/activate
   pip install -e ".[dev]"
   pytest
   ```
   You should see `3 passed`. (GitHub slow? Use the green **Code** button, **Download ZIP**, and continue from `cd`.)
3. Make an API key on **AvalAI** (avalai.ir) or **Liara** (console.liara.ir, AI section), copy `.env.example` to `.env` and fill in:
   ```
   LLM_PROVIDER=openai
   LLM_BASE_URL=https://api.avalai.ir/v1              # Liara: the base URL its console shows you
   LLM_API_KEY=your-key
   LLM_MODEL=gpt-4o-mini                              # Liara: openai/gpt-4o-mini
   ```
4. Try it:
   ```bash
   python scripts/raw_call.py      # a raw HTTP API call: see the request and the JSON response
   python scripts/first_chat.py    # the same through the openai library
   python scripts/check_setup.py   # checks everything; send a screenshot to the group
   ```

## Running

```bash
python chat.py              # talk to your agent (try /messages, /tokens, /forget)
python chat.py --simple     # plain chat, no tools (mission 1)
python scripts/raw_call.py  # see what an API call really is: the HTTP request and response
python evals/run.py         # the scoreboard (mission 6)
```

Each mission has its own check, for example `pytest tests/missions/test_m2_tools.py`.

## Checkpoints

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

در این کارگاه، به صورت گروهی و با پایتون خالص (بدون Framework) یک Agent پشتیبانی برای یک اپراتور موبایل فرضی می‌سازید. به Python، Git، VS Code و یک حساب AvalAI یا لیارا نیاز دارید. یک مدل جعلی هم داخل پروژه هست تا بدون اینترنت هم بشود کار کرد.

**پیش از کارگاه:**
۱. Python نسخه ۳.۱۱ یا بالاتر و VS Code را نصب کنید.
۲. دستورهای بخش Setup بالا را به ترتیب اجرا کنید. اگر `3 passed` را دیدید، نصب درست است.
۳. کلید API را از AvalAI یا لیارا بگیرید، فایل `.env` را پر کنید و `python scripts/check_setup.py` را اجرا کنید؛ از خروجی‌اش عکس بگیرید و در گروه بفرستید.

**اگر عقب ماندید:** فایل ZIP مرحله مورد نظر را از جدول Checkpoints بالا دانلود کنید و از همان‌جا ادامه دهید.

داده‌های پوشه `data` (مشترک‌ها، قطعی‌ها و مقاله‌های راهنما) همه ساختگی‌اند و مربوط به هیچ اپراتور واقعی نیستند.
