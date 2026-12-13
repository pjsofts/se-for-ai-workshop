"""Prompts are files, versioned like code: prompts/system.v1.md, system.v2.md..."""

from agent.config import ROOT

PROMPT_VERSION = "system.v1"


def system_prompt(facts: list[str] | None = None) -> str:
    text = (ROOT / "prompts" / f"{PROMPT_VERSION}.md").read_text(encoding="utf-8")
    if facts:
        text += "\n\nWhat you remember about this user:\n" + "\n".join(f"- {f}" for f in facts)
    return text
