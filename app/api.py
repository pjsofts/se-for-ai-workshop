"""The API layer: HTTP in, HTTP out. Run with: uv run fastapi dev app/api.py

Its jobs: input limits, request ids, idempotency, and turning failures into
clear responses. The domain logic is in app/service.py.
"""

import uuid

from fastapi import FastAPI, Header, HTTPException

from app import context
from app.llm.client import build_client
from app.schemas import TriageRequest, TriageResult
from app.service import PROMPT, TriageFailed, triage
from app.store import ResultStore

app = FastAPI(title="Ticket triage")
llm = build_client()
store = ResultStore()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "provider": llm.settings.provider}


@app.post("/triage")
def post_triage(
    request: TriageRequest,
    idempotency_key: str | None = Header(default=None),
) -> TriageResult:
    # A retried request with the same key gets the same answer, not a second run.
    if idempotency_key and (previous := store.by_idempotency_key(idempotency_key)):
        return previous

    request_id = f"r-{uuid.uuid4().hex[:8]}"
    context.request_id.set(request_id)
    try:
        ticket = triage(request.text, llm)
        result = TriageResult(request_id=request_id, status="ok", prompt=PROMPT, ticket=ticket)
    except TriageFailed as e:
        result = TriageResult(request_id=request_id, status="needs_human", prompt=PROMPT, reason=e.reason)
    store.save(result, idempotency_key)
    return result


@app.get("/triage/{request_id}")
def get_triage(request_id: str) -> TriageResult:
    result = store.get(request_id)
    if result is None:
        raise HTTPException(status_code=404, detail="unknown request id")
    return result
