"""The API contract: shapes, idempotency and clear failures. Uses the fake provider."""

import os

os.environ["LLM_PROVIDER"] = "fake"

from fastapi.testclient import TestClient  # noqa: E402

from app.api import app  # noqa: E402

client = TestClient(app)


def test_triage_returns_a_ticket():
    body = client.post("/triage", json={"text": "My SIM card is not working"}).json()
    assert body["status"] == "ok"
    assert body["ticket"]["category"] == "sim"
    assert body["prompt"] == "triage.v2"


def test_same_idempotency_key_same_answer():
    headers = {"Idempotency-Key": "k-1"}
    first = client.post("/triage", json={"text": "internet is slow"}, headers=headers).json()
    again = client.post("/triage", json={"text": "internet is slow"}, headers=headers).json()
    assert first["request_id"] == again["request_id"]


def test_empty_text_is_rejected():
    assert client.post("/triage", json={"text": ""}).status_code == 422
