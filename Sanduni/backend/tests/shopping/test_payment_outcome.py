import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.routers.shopping import get_session, payment_outcome, rejection_message


@pytest.fixture
def client():
    with TestClient(app) as api:
        yield api


def settle(client, result: dict) -> list[dict]:
    created = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"}).json()
    with SessionLocal.begin() as db:
        payment_outcome(db, get_session(db, created["id"], lock=True), result)
    response = client.get(f"/api/shopping/sessions/{created['id']}/progress",
                          headers={"X-Trace-Id": created["trace_id"]})
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize(
    ("reason", "message"),
    [
        ("daily_limit_exceeded", "The bank declined the payment: it would exceed the account's daily spending limit."),
        ("insufficient_funds", "The bank declined the payment: there are not enough funds in the account."),
        ("checkout_terms_changed", "The Merchant rejected the order because the checkout terms changed."),
    ],
)
def test_rejected_payment_records_the_reason(client, reason, message):
    rows = settle(client, {"status": "rejected", "reason": reason, "replayed": False})
    assert [(row["step"], row["message"]) for row in rows][-1] == ("payment_rejected", message)


def test_completed_payment_is_unchanged(client):
    rows = settle(client, {"status": "completed", "order_id": "order_1", "replayed": False})
    assert [(row["step"], row["message"]) for row in rows][-1] == ("completed", "Order completed")


def test_settling_twice_records_one_step(client):
    created = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"}).json()
    for _ in range(2):
        with SessionLocal.begin() as db:
            payment_outcome(db, get_session(db, created["id"], lock=True),
                            {"status": "rejected", "reason": "insufficient_funds", "replayed": False})
    rows = client.get(f"/api/shopping/sessions/{created['id']}/progress",
                      headers={"X-Trace-Id": created["trace_id"]}).json()
    assert [row["step"] for row in rows].count("payment_rejected") == 1


@pytest.mark.parametrize(
    ("reason", "message"),
    [
        (None, "Payment or order rejected."),
        ("new_code", "Payment or order rejected (reason: new_code)."),
    ],
)
def test_unknown_or_missing_reason_falls_back(reason, message):
    assert rejection_message(reason) == message
