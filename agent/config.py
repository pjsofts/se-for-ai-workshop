"""Settings. They come from the environment (or the .env file), never from the code."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "fake")  # "fake" works offline; "openai" = any OpenAI-compatible API
BASE_URL = os.getenv("LLM_BASE_URL") or "https://api.openai.com/v1"
API_KEY = os.getenv("LLM_API_KEY", "")
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
TIMEOUT = float(os.getenv("LLM_TIMEOUT", "30"))               # seconds to wait for the model
CONTEXT_BUDGET = int(os.getenv("CONTEXT_BUDGET", "1500"))     # compact the chat above this many tokens

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"          # the fictional operator's data (the agent only reads it)
RUNTIME = ROOT / ".runtime"   # what the agent writes: changed accounts, memory
