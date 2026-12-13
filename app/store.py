"""Where results live. The model remembers nothing; the system remembers everything.

An in-memory store keeps the workshop simple. In your project, use a database:
the interface (save / get / by idempotency key) stays the same.
"""

import threading

from app.schemas import TriageResult


class ResultStore:
    def __init__(self):
        self._by_id: dict[str, TriageResult] = {}
        self._by_key: dict[str, str] = {}
        self._lock = threading.Lock()

    def save(self, result: TriageResult, idempotency_key: str | None = None) -> None:
        with self._lock:
            self._by_id[result.request_id] = result
            if idempotency_key:
                self._by_key[idempotency_key] = result.request_id

    def get(self, request_id: str) -> TriageResult | None:
        return self._by_id.get(request_id)

    def by_idempotency_key(self, key: str) -> TriageResult | None:
        request_id = self._by_key.get(key)
        return self._by_id.get(request_id) if request_id else None
