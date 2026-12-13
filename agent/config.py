"""Everything configurable comes from the environment (or a .env file)."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RUNTIME = ROOT / ".runtime"  # files the agent writes: memory, created tickets


@dataclass(frozen=True)
class Settings:
    provider: str
    base_url: str | None
    api_key: str
    model: str
    timeout: float
    context_budget: int


def load_settings() -> Settings:
    env = os.getenv
    return Settings(
        provider=env("LLM_PROVIDER", "fake"),
        base_url=env("LLM_BASE_URL") or None,
        api_key=env("LLM_API_KEY", ""),
        model=env("LLM_MODEL", "gpt-4o-mini"),
        timeout=float(env("LLM_TIMEOUT", "30")),
        context_budget=int(env("CONTEXT_BUDGET", "1500")),
    )
