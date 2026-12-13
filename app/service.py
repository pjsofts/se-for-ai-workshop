"""Domain logic: turn a ticket's text into a validated Ticket.

This module never imports a provider SDK. It receives an `llm` (anything
with .complete(messages) -> str), which is what makes it testable.
"""

import json
import re

from pydantic import ValidationError

from app.llm.client import LLM
from app.prompting import load_prompt
from app.schemas import Ticket

PROMPT = "triage.v1"


class TriageFailed(Exception):
    """The model could not produce a valid Ticket. Route it to a human."""

    def __init__(self, text: str, reason: str):
        super().__init__(reason)
        self.text = text
        self.reason = reason


def build_messages(text: str) -> list[dict]:
    schema = json.dumps(Ticket.model_json_schema(), ensure_ascii=False)
    return [
        {"role": "system", "content": load_prompt(PROMPT, schema=schema)},
        {"role": "user", "content": f"<ticket>\n{text}\n</ticket>"},
    ]


def extract_json(raw: str) -> str:
    """Models wrap JSON in code fences or add a sentence around it. Cut it out."""
    raw = re.sub(r"```(?:json)?", "", raw)
    start, end = raw.find("{"), raw.rfind("}")
    return raw[start : end + 1] if start != -1 and end > start else raw


def triage(text: str, llm: LLM, tries: int = 2) -> Ticket:
    messages = build_messages(text)
    error = "no attempt made"
    for _ in range(tries):
        raw = llm.complete(messages, prompt=PROMPT)
        try:
            return Ticket.model_validate_json(extract_json(raw))
        except ValidationError as err:
            error = str(err)
            messages = messages + [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"Invalid: {err}. Return only the corrected JSON object."},
            ]
    raise TriageFailed(text, f"invalid output after {tries} tries: {error}")
