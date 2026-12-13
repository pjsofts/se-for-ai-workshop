"""The API layer: HTTP in, HTTP out. Run with: uv run fastapi dev app/api.py"""

from fastapi import FastAPI

from app.llm.client import build_client
from app.schemas import Ticket, TriageRequest
from app.service import triage

app = FastAPI(title="Ticket triage")
llm = build_client()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "provider": llm.settings.provider}


@app.post("/triage")
def post_triage(request: TriageRequest) -> Ticket:
    return triage(request.text, llm)
