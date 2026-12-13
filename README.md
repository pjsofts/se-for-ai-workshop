# Build an AI agent from scratch: the software engineering under every AI framework

Workshop repo for **Principles of Software Engineering for AI** (Hamrah Academy AI Engineering Bootcamp, week 1).

In teams, you build **My Hamrah assistant**: an agent that helps a logged-in customer of a mobile operator.
It checks their account, looks for network outages, suggests and buys internet packages (only after the
customer says yes), answers "how do I…" questions from help articles, and remembers preferences.
Plain Python, no framework, no classes to learn: lists, dicts, functions and one loop.

Try the finished agent with: *"My internet is very slow. What should I do?"* It checks your account,
checks for an outage in your city, sees that your data is almost finished, and offers a package.
That one question needs four steps. Making that work is what an agent is.

| Mission | You learn | The software-engineering idea | You write |
|---|---|---|---|
| 1 | The API call and the messages array | One HTTP request. The model remembers nothing: your code keeps the list | `agent/llm.py`, `agent/conversation.py` |
| 2 | Tools | A function, a JSON schema that describes it, and a table | `agent/tools.py` |
| 3 | The agent loop | A loop with a stop rule, a step limit, and approval before spending money | `agent/loop.py` |
| 4 | RAG | Search: find the right article, give it to the model, name the source | `agent/rag.py` |
| 5 | Memory and compaction | Storage, and a limited resource (the context window) | `agent/memory.py`, `agent/compaction.py` |
| 6 | Evals | Testing something that isn't the same every time | `evals/run.py`, `evals/cases.jsonl` |

**Project 2, the mini coding agent** (`coder/`): the same loop with different tools. It reads code,
runs the tests and fixes a bug, and asks before it changes a file. See [coder/README.md](coder/README.md).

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
python -m coder             # project 2: the coding agent fixes a bug in a small example project
python viz/server.py        # the visualizer: watch the agent run, line by line (see viz/README.md)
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

Earlier versions of this workshop: the support bot is on the `v2-support` branch, ticket triage on `v1-triage`.

## Layout

```
agent/
  llm.py           the API call: one HTTP POST (mission 1)
  fake_llm.py      the offline fake model (you don't need to read it)
  conversation.py  the messages array                          (mission 1)
  accounts.py      the customer accounts, and who is logged in
  tools.py         tool functions, schemas, execute()           (mission 2)
  loop.py          the agent loop                               (mission 3)
  rag.py           keyword search over the help articles        (mission 4)
  memory.py        long-term memory, one list of facts per customer (mission 5)
  compaction.py    summarizing old messages                     (mission 5)
coder/             project 2: the mini coding agent
prompts/           system prompts, versioned like code
data/              fictional accounts, packages, outages and Persian help articles
evals/             12 cases and the runner                      (mission 6)
tests/             setup check, one check per mission, the coding agent's and the visualizer's checks
viz/               the visualizer for the projector
docs/design.md     design-doc template for your own agent
chat.py            the terminal chat
```

---

## راهنمای فارسی

در این کارگاه، به صورت گروهی و با پایتون خالص (بدون Framework) «دستیار همراه من» را می‌سازید: یک Agent که به مشترکِ واردشده کمک می‌کند. حسابش را می‌بیند، قطعی شبکه را بررسی می‌کند، بسته اینترنت پیشنهاد می‌دهد و فقط با «بله»ی مشترک می‌خرد، از مقاله‌های راهنما جواب می‌دهد و ترجیح‌ها را به خاطر می‌سپارد. پروژه دوم یک Agent برنامه‌نویس کوچک است (پوشه `coder`) که تست‌ها را اجرا می‌کند و باگ را درست می‌کند. به Python، Git، VS Code و یک حساب AvalAI یا لیارا نیاز دارید. یک مدل جعلی هم داخل پروژه هست تا بدون اینترنت هم بشود کار کرد.

**پیش از کارگاه:**
۱. Python نسخه ۳.۱۱ یا بالاتر و VS Code را نصب کنید.
۲. دستورهای بخش Setup بالا را به ترتیب اجرا کنید. اگر `3 passed` را دیدید، نصب درست است.
۳. کلید API را از AvalAI یا لیارا بگیرید، فایل `.env` را پر کنید و `python scripts/check_setup.py` را اجرا کنید؛ از خروجی‌اش عکس بگیرید و در گروه بفرستید.

**اگر عقب ماندید:** فایل ZIP مرحله مورد نظر را از جدول Checkpoints بالا دانلود کنید و از همان‌جا ادامه دهید.

داده‌های پوشه `data` (مشترک‌ها، بسته‌ها، قطعی‌ها و مقاله‌های راهنما) همه ساختگی‌اند و مربوط به هیچ اپراتور واقعی نیستند.
