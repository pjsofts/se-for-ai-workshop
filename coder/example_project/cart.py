"""A tiny shop. The coding agent's practice project: it has one bug."""


def total(prices: list[float], discount_percent: float = 0) -> float:
    """Add up the prices, then take off the discount (10 means 10% off)."""
    subtotal = sum(prices)
    return subtotal - subtotal * discount_percent


def most_expensive(prices: list[float]) -> float | None:
    return max(prices) if prices else None
