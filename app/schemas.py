"""Contracts at the boundary: the shapes that cross between layers."""

from pydantic import BaseModel, Field


class Ticket(BaseModel):
    """Exercise 1: write the contract.

    TODO: category (billing, network, sim, other), urgency (low, medium, high)
    and a short summary. Use Literal so an invented value fails validation.
    """


class TriageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)
