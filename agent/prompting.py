"""Prompts are files, versioned like code: prompts/system.v1.md, system.v2.md..."""

from agent import config

PROMPT_VERSION = "system.v2"


def system_prompt(customer: dict, facts: list[str] | None = None) -> str:
    text = (config.ROOT / "prompts" / f"{PROMPT_VERSION}.md").read_text(encoding="utf-8")
    text += f"\n\nThe logged-in customer is {customer['name']}."
    if facts:
        text += "\nWhat you remember about them:\n" + "\n".join(f"- {fact}" for fact in facts)
    return text
