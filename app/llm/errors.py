"""The failures a provider can raise. The gateway decides what to do with each."""


class LLMError(Exception):
    """Base class for every model-call failure."""


class Timeout(LLMError):
    """The call took longer than its timeout."""


class RateLimited(LLMError):
    """HTTP 429. retry_after is in seconds, if the provider said."""

    def __init__(self, message: str = "rate limited", retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class ServerError(LLMError):
    """HTTP 5xx or a broken connection: worth a retry."""


class BudgetExceeded(LLMError):
    """The request is too large to send. Raised before any call is made."""


class AllProvidersFailed(LLMError):
    """Every model and every attempt failed."""
