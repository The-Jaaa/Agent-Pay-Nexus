from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import CheckoutSnapshot, Product, now_utc
from app.services.merchant_service import withdraw_checkout


ADMIN = {"X-Admin-Token": "test-admin"}
SHOPPING = {"X-AgentPay-Caller": "shopping-agent", "X-Service-Token": "test-shopping"}


@pytest.fixture
def pending_checkout():
    with TestClient(app) as client:
        assert client.post("/api/admin/reset-all", headers=ADMIN).status_code == 200
        created = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"})
        assert created.status_code == 201, created.json()
        session = created.json()
        trace = session["trace_id"]
        selected = client.post(
            f"/api/shopping/sessions/{session['id']}/select",
            headers={"X-Trace-Id": trace},
            json={"product_id": "product-sony", "quantity": 1},
        )
        assert selected.status_code == 200, selected.json()
        yield client, selected.json(), trace


def withdrawal_events(client, trace):
    response = client.get("/api/audit/events", params={"trace_id": trace, "component": "merchant"}, headers=ADMIN)
    assert response.status_code == 200, response.json()
    return [event for event in response.json() if event["event_type"] == "checkout.withdrawn"]


def test_withdraw_pending_checkout_records_rejection_and_allows_replacement(pending_checkout):
    client, checkout, trace = pending_checkout
    checkout_id = checkout["checkout_id"]
    with SessionLocal.begin() as db:
        stock = db.get(Product, "product-sony").stock
        assert withdraw_checkout(db, checkout_id, trace, None) is True

    replacement = client.post(
        "/api/merchant/checkouts",
        headers={**SHOPPING, "X-Trace-Id": trace},
        json={"cart_id": checkout["cart_id"]},
    )
    assert replacement.status_code == 201, replacement.json()
    replacement_id = replacement.json()["checkout_id"]
    response = client.get("/api/merchant/checkouts")
    assert response.status_code == 200, response.json()
    rows = {row["id"]: row for row in response.json()}
    assert replacement_id != checkout_id
    assert rows[checkout_id]["status"] == "rejected"
    assert rows[replacement_id]["status"] == "pending_approval"
    assert rows[replacement_id]["cart_id"] == rows[checkout_id]["cart_id"] == checkout["cart_id"]
    with SessionLocal() as db:
        assert db.get(Product, "product-sony").stock == stock

    event, = withdrawal_events(client, trace)
    assert event["outcome"] == "rejected"
    assert event["details"] == {"checkout_id": checkout_id, "reason": "shopper_rejected"}


def test_withdraw_is_idempotent_and_requires_matching_trace(pending_checkout):
    client, checkout, trace = pending_checkout
    checkout_id = checkout["checkout_id"]
    with SessionLocal.begin() as db:
        assert withdraw_checkout(db, checkout_id, "trace_other", None) is False
        assert withdraw_checkout(db, "missing_checkout", trace, None) is False
        assert withdraw_checkout(db, checkout_id, trace, "changed_mind") is True
        assert withdraw_checkout(db, checkout_id, trace, "second_attempt") is False
    with SessionLocal.begin() as db:
        assert withdraw_checkout(db, checkout_id, trace, None) is False

    event, = withdrawal_events(client, trace)
    assert event["details"] == {"checkout_id": checkout_id, "reason": "changed_mind"}
    assert withdrawal_events(client, "trace_other") == []


def test_withdraw_leaves_non_pending_and_expired_checkouts_unchanged(pending_checkout):
    client, checkout, trace = pending_checkout
    checkout_id = checkout["checkout_id"]
    with SessionLocal.begin() as db:
        snapshot = db.get(CheckoutSnapshot, checkout_id)
        for status in ("verified", "completed", "payment_rejected", "expired"):
            snapshot.status = status
            db.flush()
            assert withdraw_checkout(db, checkout_id, trace, None) is False
            assert snapshot.status == status

        snapshot.status = "pending_approval"
        snapshot.expires_at = now_utc() - timedelta(seconds=1)
        db.flush()
        assert withdraw_checkout(db, checkout_id, trace, None) is False
        assert snapshot.status == "pending_approval"

    assert withdrawal_events(client, trace) == []
