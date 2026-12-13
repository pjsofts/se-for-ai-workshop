"""Contracts at the boundary: the shapes that cross between layers."""

from typing import Literal

from pydantic import BaseModel, Field


class Ticket(BaseModel):
    """The contract between the model and the rest of the code.

    Literal turns "the model invented a category" from a silent bug
    into a validation error.
    """

    category: Literal["billing", "network", "sim", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(max_length=200)
    language: Literal["fa", "en"]


class TriageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)


class TriageResult(BaseModel):
    """What the API returns. A failure is a normal, explicit outcome, not a 500."""

    request_id: str
    status: Literal["ok", "needs_human"]
    prompt: str
    ticket: Ticket | None = None
    reason: str | None = None
