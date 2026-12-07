import os

import httpx
import pytest
from fastapi.testclient import TestClient


PRODUCT_ID = "product-sony"
EXPECTED_ORDERED_EVENTS = [
    ("shopping-agent", "shopping.session.created", "success"),
    ("shopping-agent", "shopping.catalogue.searched", "success"),
    ("merchant", "cart.created", "success"),
    ("merchant", "checkout.jwt.created", "success"),
    ("secure-wallet", "checkout.review.requested", "pending"),
    ("secure-wallet", "checkout.approved", "success"),
    ("merchant", "checkout.mandate.verified", "success"),
    ("mock-bank", "payment.authorization", "approved"),
]


@pytest.fixture
def purchase_client():
    if url := os.getenv("AGENTPAY_E2E_URL"):
        token = os.getenv("AGENTPAY_E2E_ADMIN_TOKEN")
        if not token:
            pytest.fail("Set AGENTPAY_E2E_ADMIN_TOKEN when running against AGENTPAY_E2E_URL")
        with httpx.Client(base_url=url) as client:
            yield client, {"X-Admin-Token": token}
        return

    from app.main import app

    with TestClient(app) as client:
        yield client, {"X-Admin-Token": os.environ["ADMIN_TOKEN"]}


def checked_json(response: httpx.Response, status_code: int = 200):
    assert response.status_code == status_code, (
        f"{response.request.method} {response.request.url.path} returned "
        f"{response.status_code}, expected {status_code}"
    )
    return response.json()


def merchant_stock(client: httpx.Client) -> int:
    products = checked_json(client.get("/api/merchant/products"))
    product = next((row for row in products if row["id"] == PRODUCT_ID), None)
    assert product is not None, "Merchant catalogue is missing the selected product"
    return product["stock"]


def merchant_orders(client: httpx.Client, checkout_id: str) -> list[dict]:
    orders = checked_json(client.get("/api/merchant/orders"))
    return [row for row in orders if row["checkout_id"] == checkout_id]


def bank_debits(client: httpx.Client) -> list[dict]:
    ledger = checked_json(client.get("/api/bank/ledger"))
    return [row for row in ledger if row["type"] == "debit"]


def audit_trace(client: httpx.Client, trace_id: str, admin_headers: dict[str, str]) -> list[dict]:
    events = checked_json(client.get("/api/audit/events", params={"trace_id": trace_id}, headers=admin_headers))
    return list(reversed(events))


def test_full_purchase_flow_is_traced_end_to_end(purchase_client):
    client, admin_headers = purchase_client
    checked_json(client.post("/api/admin/reset-all", headers=admin_headers))
    session = checked_json(client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"}), 201)
    trace_id = session["trace_id"]
    client.headers["X-Trace-Id"] = trace_id
    session_url = f"/api/shopping/sessions/{session['id']}"

    offers = checked_json(client.get(f"{session_url}/offers"))
    assert any(row["product_id"] == PRODUCT_ID for row in offers), "Shopping Agent omitted the Sony offer"
    initial_stock = merchant_stock(client)
    checkout = checked_json(client.post(f"{session_url}/select", json={"product_id": PRODUCT_ID, "quantity": 1}))
    checkout_id = checkout["checkout_id"]

    reviews = checked_json(client.get("/api/wallet/reviews"))
    review = next((row for row in reviews if row["id"] == checkout_id), None)
    assert review and (review["total"], review["budget"], review["approval_status"]) == (
        "128.00", "150.00", "pending",
    ), "Wallet review is missing or has incorrect terms"
    assert review["items"] and review["items"][0]["name"] == "Sony WH-CH720N", "Wallet review has the wrong item"
    approval_url = f"/api/wallet/reviews/{review['review_id']}/approve"
    approval_body = {"credential_id": "credential-demo"}
    approval = checked_json(client.post(approval_url, json=approval_body))
    assert approval["status"] == "approved", "Wallet approval failed"
    assert approval["mandate_verification"] == "accepted", "Merchant did not accept the checkout mandate"
    assert approval["payment_outcome"] == "approved", "Bank did not approve the payment"
    assert approval["order"]["status"] == "completed", "Wallet did not report a completed order"
    order_id = approval["order"]["order_id"]

    checkouts = checked_json(client.get("/api/merchant/checkouts"))
    assert any(row["id"] == checkout_id and row["status"] == "completed" for row in checkouts), (
        "Merchant checkout is missing or incomplete"
    )
    orders = merchant_orders(client, checkout_id)
    assert len(orders) == 1 and orders[0]["id"] == order_id, "Merchant expected one matching order"
    transaction_id = orders[0]["payment_transaction_id"]
    debits = bank_debits(client)
    assert len(debits) == 1 and (debits[0]["transaction_id"], debits[0]["amount"]) == (transaction_id, "128.00"), (
        "Bank expected a single 128.00 debit for the Merchant transaction"
    )
    assert merchant_stock(client) == initial_stock - 1, "Merchant stock did not decrease by one"
    progress = checked_json(client.get(f"{session_url}/progress"))
    assert any(row["step"] == "completed" for row in progress), "Shopping Agent progress did not report completion"
    mandates = checked_json(client.get("/api/wallet/mandates"))
    assert any((row["checkout_id"], row["type"], row["status"]) == (checkout_id, "PaymentMandate", "consumed")
               for row in mandates), "Wallet PaymentMandate was not consumed"

    events = audit_trace(client, trace_id, admin_headers)
    assert len(events) == 10, "Audit trace expected ten purchase events"
    steps = [(row["component"], row["event_type"], row["outcome"]) for row in events]
    assert steps[:8] == EXPECTED_ORDERED_EVENTS, "Audit trace has an unexpected purchase sequence"
    # These events share a transaction and their created_at timestamps can tie.
    assert set(steps[8:]) == {
        ("merchant", "order.completed", "success"),
        ("secure-wallet", "payment.result.forwarded", "success"),
    }, "Audit trace must end with Merchant completion and Wallet forwarding"
    assert all(row["trace_id"] == trace_id for row in events), "Audit trace contains an event from another purchase"
    assert all(row["transaction_id"] == transaction_id for row in events[-3:]), (
        "Audit payment, Merchant completion and Wallet forwarding must share the Bank transaction ID"
    )

    replay = checked_json(client.post(approval_url, json=approval_body))
    assert replay["replayed"] is True, "Wallet did not recognize the approval replay"
    assert bank_debits(client) == debits, "Approval replay changed the Bank debits"
    assert merchant_orders(client, checkout_id) == orders, "Approval replay changed the Merchant orders"
    replay_events = audit_trace(client, trace_id, admin_headers)
    assert sorted(row["id"] for row in replay_events) == sorted(row["id"] for row in events), (
        "Approval replay changed the purchase audit events"
    )
