import os
from pathlib import Path

TEST_DB = Path(__file__).with_name("test_agentpay.db")
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["ADMIN_TOKEN"] = "test-admin"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def build_approved_checkout(client: TestClient, product_id: str = "product-sony") -> tuple[str, str]:
    session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 200, "constraints": {}}).json()
    cart_response = client.post("/api/merchant/carts", json={"session_id": session["id"], "product_id": product_id, "quantity": 1})
    assert cart_response.status_code == 201
    checkout = client.post(f"/api/merchant/checkouts/{cart_response.json()['id']}").json()
    approval = client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": "credential-demo"})
    assert approval.status_code == 200
    payment_mandate = next(row for row in approval.json()["mandates"] if row["type"] == "PaymentMandate")
    return checkout["id"], payment_mandate["id"]


def test_connected_flow_is_idempotent_and_completes_order_once():
    with TestClient(app) as client:
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "test-admin"})
        checkout_id, mandate_id = build_approved_checkout(client)
        request = {"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "same-request-0001"}
        first = client.post("/api/bank/authorize", json=request)
        replay = client.post("/api/bank/authorize", json=request)
        assert first.status_code == 200
        assert first.json()["outcome"] == "approved"
        assert replay.json()["replayed"] is True
        assert len(client.get("/api/bank/ledger").json()) == 1

        complete = client.post("/api/merchant/orders/complete", json={"transaction_id": first.json()["id"]})
        complete_again = client.post("/api/merchant/orders/complete", json={"transaction_id": first.json()["id"]})
        assert complete.json()["status"] == "completed"
        assert complete_again.json()["replayed"] is True
        assert len(client.get("/api/merchant/orders").json()) == 1
        assert client.get("/api/merchant/checkouts").json()[0]["id"] == checkout_id

        events = client.get("/api/audit/events").json()
        assert any(event["event_type"] == "payment.result.replayed" for event in events)
        assert all(event["outcome"] for event in events)


def test_conflicting_request_with_same_idempotency_key_is_rejected_and_audited():
    with TestClient(app) as client:
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "test-admin"})
        _, first_mandate = build_approved_checkout(client, "product-jbl")
        first = client.post("/api/bank/authorize", json={"payment_mandate_id": first_mandate, "account_id": "account-demo", "idempotency_key": "conflicting-key-001"})
        assert first.status_code == 200
        _, second_mandate = build_approved_checkout(client, "product-keyboard")
        conflict = client.post("/api/bank/authorize", json={"payment_mandate_id": second_mandate, "account_id": "account-demo", "idempotency_key": "conflicting-key-001"})
        assert conflict.status_code == 409
        events = client.get("/api/audit/events?component=mock-bank&outcome=failure").json()
        assert any(event["event_type"] == "payment.idempotency_conflict" for event in events)


def test_declined_payment_has_no_ledger_entry_but_has_result_and_audit():
    with TestClient(app) as client:
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "test-admin"})
        client.post("/api/admin/scenarios/B", headers={"X-Admin-Token": "test-admin"})
        _, mandate_id = build_approved_checkout(client)
        result = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "declined-request-1"})
        assert result.json()["outcome"] == "declined"
        assert result.json()["reason"] == "insufficient_funds"
        assert client.get("/api/bank/ledger").json() == []
        events = client.get("/api/audit/events?component=mock-bank&outcome=declined").json()
        assert any(event["transaction_id"] == result.json()["id"] for event in events)


def test_admin_actions_require_authorization():
    with TestClient(app) as client:
        assert client.post("/api/admin/reset-all").status_code == 403

