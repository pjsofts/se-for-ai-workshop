"""All configuration comes from the environment (or a local .env file).

Nothing about the model, the gateway or the keys is hard-coded anywhere else.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    provider: str
    base_url: str | None
    api_key: str
    model: str
    fallback_model: str | None
    timeout: float
    max_output_tokens: int
    max_input_tokens: int
    price_in_per_m: float
    price_out_per_m: float
    chaos_inner: str
    chaos_fail: float
    chaos_slow: float
    chaos_bad_json: float
    chaos_slow_seconds: float
    chaos_seed: int


def load_settings() -> Settings:
    env = os.getenv
    return Settings(
        provider=env("LLM_PROVIDER", "fake"),
        base_url=env("LLM_BASE_URL") or None,
        api_key=env("LLM_API_KEY", ""),
        model=env("LLM_MODEL", "gpt-4o-mini"),
        fallback_model=env("LLM_FALLBACK_MODEL") or None,
        timeout=float(env("LLM_TIMEOUT", "20")),
        max_output_tokens=int(env("LLM_MAX_OUTPUT_TOKENS", "300")),
        max_input_tokens=int(env("MAX_INPUT_TOKENS", "4000")),
        price_in_per_m=float(env("PRICE_IN_PER_M", "0")),
        price_out_per_m=float(env("PRICE_OUT_PER_M", "0")),
        chaos_inner=env("CHAOS_INNER", "fake"),
        chaos_fail=float(env("CHAOS_FAIL", "0.3")),
        chaos_slow=float(env("CHAOS_SLOW", "0.2")),
        chaos_bad_json=float(env("CHAOS_BAD_JSON", "0.2")),
        chaos_slow_seconds=float(env("CHAOS_SLOW_SECONDS", "10")),
        chaos_seed=int(env("CHAOS_SEED", "42")),
    )
