"""Domain logic: turn a ticket's text into a validated Ticket.

This module never imports a provider SDK. It receives an `llm` (anything
with .complete(messages) -> str), which is what makes it testable.
"""

from app.llm.client import LLM
from app.schemas import Ticket

PROMPT = "triage.v1"


class TriageFailed(Exception):
    """The model could not produce a valid Ticket. Route it to a human."""


def triage(text: str, llm: LLM, tries: int = 2) -> Ticket:
    # Exercise 1:
    #   1. build the messages: the prompt (load_prompt(PROMPT, schema=...))
    #      as the system message, the ticket inside <ticket></ticket> as the user message
    #   2. call llm.complete(messages, prompt=PROMPT)
    #   3. validate with Ticket.model_validate_json(...)
    #   4. on ValidationError: send the error back once, then raise TriageFailed
    raise NotImplementedError("Exercise 1: implement triage()")
