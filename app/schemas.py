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


class TriageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)
