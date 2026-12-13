"""Check your laptop before the workshop.

    python scripts/check_setup.py

It checks Python, the virtual environment, git, the packages, your .env file
and, if a provider is configured, makes one tiny real API call.
Send a screenshot of the result to the group.
"""

import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
problems = []


def report(ok: bool, label: str, hint: str = "") -> None:
    print(f"[{'OK  ' if ok else 'FAIL'}] {label}")
    if not ok:
        problems.append(label)
        if hint:
            print(f"       -> {hint}")


# 1. Python
v = sys.version_info
report(v >= (3, 11), f"Python {v.major}.{v.minor}.{v.micro}", "install Python 3.11 or newer from python.org")

# 2. Virtual environment
in_venv = sys.prefix != sys.base_prefix
report(in_venv, "running inside a virtual environment",
       "activate it: .venv\\Scripts\\activate (Windows) or source .venv/bin/activate (macOS/Linux)")

# 3. git
git = shutil.which("git")
if git:
    version = subprocess.run([git, "--version"], capture_output=True, text=True).stdout.strip()
    report(True, version)
else:
    report(False, "git", "install git from git-scm.com, then open a new terminal")

# 4. Packages
for name in ["openai", "dotenv", "pytest"]:
    try:
        module = importlib.import_module(name)
        report(True, f"package {name} {getattr(module, '__version__', '')}".strip())
    except ImportError:
        report(False, f"package {name}", 'run: pip install -e ".[dev]"')

# 5. .env and a real call
env_file = ROOT / ".env"
report(env_file.exists(), ".env file exists", "copy .env.example to .env and fill it in")
if env_file.exists():
    from dotenv import load_dotenv

    load_dotenv(env_file)
    provider = os.getenv("LLM_PROVIDER", "fake")
    if provider != "openai":
        print("[INFO] LLM_PROVIDER is not 'openai': skipping the real API call (fine for offline work)")
    else:
        base_url, key, model = os.getenv("LLM_BASE_URL"), os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL")
        report(bool(base_url), f"LLM_BASE_URL = {base_url}", "set it to your provider's address")
        report(bool(key), f"LLM_API_KEY is set ({(key or '')[:4]}...)", "paste your API key")
        report(bool(model), f"LLM_MODEL = {model}", "for example gpt-4o-mini (AvalAI) or openai/gpt-4o-mini (Liara)")
        if base_url and key and model:
            try:
                from openai import OpenAI

                client = OpenAI(base_url=base_url, api_key=key, timeout=30, max_retries=1)
                reply = client.chat.completions.create(
                    model=model, messages=[{"role": "user", "content": "Reply with exactly: OK"}])
                answer = (reply.choices[0].message.content or "").strip()
                report(True, f"real API call works: the model said {answer[:40]!r}")
            except Exception as e:  # show the reason, whatever it is
                report(False, f"real API call failed: {type(e).__name__}: {str(e)[:200]}",
                       "check the base URL, the key, the model name and your account credit")

print()
if problems:
    print(f"{len(problems)} problem(s) to fix. If you are stuck, send a screenshot of this output to the group.")
    sys.exit(1)
print("All good: your laptop is ready for the workshop.")
