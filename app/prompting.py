"""Prompts are files in app/prompts/, versioned in git: triage.v1.md, triage.v2.md...

The version name (e.g. "triage.v1") goes into every log line, so you can
always answer "which prompt produced this answer?".
"""

from pathlib import Path

PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(version: str, **values: str) -> str:
    text = (PROMPTS_DIR / f"{version}.md").read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text
