from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.database import SessionLocal
from app.main import app
from app.models import BankAuthorization, Product, WalletReview, now_utc
from app.security import require_checkout_claims


ADMIN = {"X-Admin-Token": "test-admin"}
SHOPPING = {"X-AgentPay-Caller": "shopping-agent", "X-Service-Token": "test-shopping"}
WALLET = {"X-AgentPay-Caller": "secure-wallet", "X-Service-Token": "test-wallet"}
AUDIT = {"X-AgentPay-Caller": "audit", "X-Service-Token": "test-audit"}


@pytest.fixture
def client():
    with TestClient(app) as api:
        assert api.post("/api/admin/reset-all", headers=ADMIN).status_code == 200
        yield api


def new_session(client, query="headphones", budget="150.00"):
    response = client.post("/api/shopping/sessions", json={"query": query, "budget": budget})
    assert response.status_code == 201, response.json()
    session = response.json()
    assert response.headers["X-Trace-Id"] == session["trace_id"]
    return session


def trace(session):
    return {"X-Trace-Id": session["trace_id"]}


def select_product(client, session, product="product-sony", quantity=1):
    return client.post(f"/api/shopping/sessions/{session['id']}/select", headers=trace(session),
                       json={"product_id": product, "quantity": quantity})


def shop(client, product="product-sony", query="headphones", quantity=1, budget="150.00"):
    session = new_session(client, query, budget)
    selected = select_product(client, session, product, quantity)
    assert selected.status_code == 200, selected.json()
    checkout = selected.json()
    review = next(row for row in client.get("/api/wallet/reviews").json() if row["id"] == checkout["checkout_id"])
    return session, checkout, review


def decide(client, session, review, decision="approve"):
    return client.post(f"/api/wallet/reviews/{review['review_id']}/{decision}", json={}, headers=trace(session))


def test_approved_contract_routes_are_registered():
    path = Path(__file__).resolve().parents[2] / "docs" / "API_CONTRACTS.md"
    expected = re.findall(r"`(GET|POST|PUT) (/api/[^\x60]+)`", path.read_text(encoding="utf-8"))
    actual = {(method.upper(), path) for path, operations in app.openapi()["paths"].items() for method in operations}
    assert len(set(expected)) == 32
    assert set(expected) <= actual


def test_shopper_approval_completes_order_and_replays_once(client):
    session, checkout, review = shop(client)
    assert require_checkout_claims(checkout["checkout_jwt"]).checkout_id == checkout["checkout_id"]
    assert select_product(client, session).json() == checkout
    assert review["cart_id"] == checkout["cart_id"]
    assert client.get("/api/merchant/orders").json() == []
    assert client.get("/api/bank/ledger").json() == []

    first = decide(client, session, review)
    assert first.status_code == 200, first.json()
    result = first.json()
    assert (result["mandate_verification"], result["payment_outcome"]) == ("accepted", "approved")
    assert result["order"]["status"] == "completed"
    assert decide(client, session, review).json() == {**result, "replayed": True}
    assert len(client.get("/api/merchant/orders").json()) == len(client.get("/api/bank/ledger").json()) == 1
    assert client.get("/api/bank/accounts").json()[0]["balance"] == "372.00"
    assert client.get("/api/merchant/products", params={"q": "sony"}).json()[0]["stock"] == 11
    assert all("signature" not in view and "payload" not in view for view in client.get("/api/wallet/mandates").json())

    timeline = client.get("/api/audit/events", params={"trace_id": session["trace_id"]}, headers=ADMIN).json()
    events = {event["event_type"] for event in timeline}
    assert {"checkout.mandate.verified", "payment.authorization", "payment.result.forwarded", "order.completed"} <= events
    assert decide(client, session, review, "reject").json()["code"] == "decision_conflict"


def test_concurrent_wallet_retries_share_the_same_order(client):
    session, _, review = shop(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        replies = list(pool.map(lambda _: decide(client, session, review).json(), range(2)))
    assert sorted(reply["replayed"] for reply in replies) == [False, True]
    assert replies[0]["order"]["order_id"] == replies[1]["order"]["order_id"]
    assert len(client.get("/api/bank/ledger").json()) == 1


def test_search_parses_query_budget_and_quantity(client):
    session = new_session(client, "Two Sony headphones under 260 dollars", "300.00")
    assert session["understood"] == {"keywords": ["sony", "headphones"], "max_price": "260.00", "quantity": 2}
    url = f"/api/shopping/sessions/{session['id']}/offers"
    response = client.get(url, headers=trace(session))
    assert response.json() == [{"product_id": "product-sony", "name": "Sony WH-CH720N", "price": "128.00",
                                "currency": "USD", "stock": 12, "category": "headphones", "image_url": None}]
    assert client.get(url, headers={"X-Trace-Id": "trace_wrong"}).json()["code"] == "trace_mismatch"
    assert select_product(client, session, quantity=3).json()["code"] == "over_budget"
    assert select_product(client, session, quantity=2).status_code == 200

    unclear = new_session(client, "I want something")
    assert unclear["status"] == "clarification_required" and unclear["clarification"]
    assert client.get(f"/api/shopping/sessions/{unclear['id']}/offers", headers=trace(unclear)).json() == []
    assert select_product(client, unclear).status_code == 409


def test_offers_include_catalogue_image_and_category(client, monkeypatch):
    try:
        with monkeypatch.context() as config:
            config.setenv("AGENTPAY_CATALOGUE", "full")
            config.delenv("AGENTPAY_LLM_PROVIDER", raising=False)
            assert client.post("/api/admin/reset-all", headers=ADMIN).status_code == 200
            session = new_session(client, "Essence mascara lash princess", "20.00")
            response = client.get(f"/api/shopping/sessions/{session['id']}/offers", headers=trace(session))
            assert response.status_code == 200
            offer, = response.json()
            assert offer["product_id"] == "product-dj-1"
            assert offer["category"] == "beauty"
            assert offer["image_url"].startswith("/catalogue/")
            assert (Path(__file__).resolve().parents[2] / "frontend/public" / offer["image_url"].lstrip("/")).is_file()
    finally:
        # Restore the suite's basic fixture for subsequent tests.
        assert client.post("/api/admin/reset-all", headers=ADMIN).status_code == 200


def test_original_headphone_offers_keep_price_order_and_nullable_images(client):
    session = new_session(client)
    response = client.get(f"/api/shopping/sessions/{session['id']}/offers", headers=trace(session))
    assert response.status_code == 200
    assert response.json() == [
        {"product_id": "product-jbl", "name": "JBL Tune 770NC", "price": "99.00", "currency": "USD",
         "stock": 8, "category": "headphones", "image_url": None},
        {"product_id": "product-sony", "name": "Sony WH-CH720N", "price": "128.00", "currency": "USD",
         "stock": 12, "category": "headphones", "image_url": None},
    ]


def test_rejected_checkout_requires_a_new_review(client):
    session, checkout, review = shop(client)
    first = decide(client, session, review, "reject")
    assert first.json() == {"checkout_id": checkout["checkout_id"], "status": "rejected"}
    assert decide(client, session, review, "reject").json() == first.json()
    assert decide(client, session, review).status_code == 409
    assert client.get("/api/wallet/mandates").json() == client.get("/api/bank/ledger").json() == []
    replacement = select_product(client, session).json()
    assert replacement["cart_id"] == checkout["cart_id"]
    assert replacement["checkout_id"] != checkout["checkout_id"]


def test_changed_cart_supersedes_old_checkout_without_signing(client):
    session, checkout, review = shop(client, budget="300.00")
    second = select_product(client, session, quantity=2).json()
    assert second["cart_id"] == checkout["cart_id"] and second["checkout_id"] != checkout["checkout_id"]
    old = decide(client, session, review)
    assert old.status_code == 409 and old.json()["code"] == "checkout_terms_changed"
    assert client.get("/api/wallet/mandates").json() == client.get("/api/bank/transactions").json() == []


def test_price_change_blocks_approval_and_requests_fresh_terms(client):
    session, _, review = shop(client)
    with SessionLocal.begin() as db:
        db.get(Product, "product-sony").price = Decimal("130.00")
    result = decide(client, session, review)
    assert result.status_code == 409 and result.json()["code"] == "checkout_terms_changed"
    assert client.get("/api/bank/ledger").json() == []
    selected = select_product(client, session)
    assert selected.status_code == 200
    assert require_checkout_claims(selected.json()["checkout_jwt"]).total == "130.00"


@pytest.mark.parametrize("invalid_token", [False, True])
def test_expired_or_invalid_review_token_cannot_authorize(client, monkeypatch, invalid_token):
    from app.routers import wallet

    session, _, review = shop(client)
    if invalid_token:
        with SessionLocal.begin() as db:
            db.get(WalletReview, review["review_id"]).checkout_jwt = "invalid.token.value"
    else:
        monkeypatch.setattr(wallet, "now_utc", lambda: now_utc() + timedelta(minutes=11))
    response = decide(client, session, review)
    assert response.status_code == 409 and response.json()["code"] == "checkout_expired"
    assert client.get("/api/bank/ledger").json() == []


def test_direct_service_routes_bind_jwt_and_trace(client):
    session = new_session(client)
    headers = {**SHOPPING, **trace(session)}
    url = f"/api/merchant/carts/{session['id']}/items"
    body = {"product_id": "product-sony", "quantity": 1}
    assert client.put(url, json=body).status_code == 403
    cart = client.put(url, headers=headers, json=body).json()
    assert client.put(url, headers=headers, json=body).json() == cart
    new = client.post("/api/merchant/checkouts", headers=headers, json={"cart_id": cart["cart_id"]})
    replay = client.post("/api/merchant/checkouts", headers=headers, json={"cart_id": cart["cart_id"]})
    assert new.status_code == 201 and replay.status_code == 200 and new.json() == replay.json()
    checkout = new.json()
    terms = {"checkout_id": checkout["checkout_id"], "checkout_hash": checkout["checkout_hash"], "currency": "USD"}
    review = {"checkout_id": checkout["checkout_id"], "session_id": session["id"],
              "checkout_jwt": checkout["checkout_jwt"], "mandate_content": {
                  "checkout": {**terms, "total": checkout["total"]},
                  "payment": {**terms, "merchant_id": "merchant-demo", "amount": checkout["total"]},
              }}
    assert client.post("/api/wallet/reviews", headers=headers, json={**review, "checkout_jwt": "invalid.token.value"}).status_code == 422
    assert client.post("/api/wallet/reviews", headers=headers, json=review).status_code == 201
    assert client.post(f"/api/merchant/checkouts/{cart['cart_id']}").json()["code"] == "checkout_contract_in_use"
    wallet_headers = {**WALLET, **trace(session)}
    pending = client.post(f"/api/shopping/sessions/{session['id']}/mandates", headers=wallet_headers,
                          json={"checkout_id": checkout["checkout_id"], "decision": "pending"})
    assert pending.json() == {"accepted": False, "result": "pending"}
    assert client.get("/api/bank/ledger").json() == []


def test_cart_updates_add_and_replace_quantities_without_losing_other_items(client):
    session = new_session(client, budget="450.00")
    headers = {**SHOPPING, **trace(session)}
    url = f"/api/merchant/carts/{session['id']}/items"
    first = client.put(url, headers=headers, json={"product_id": "product-sony", "quantity": 1}).json()
    second = client.put(url, headers=headers, json={"product_id": "product-jbl", "quantity": 2}).json()
    assert second["cart_id"] == first["cart_id"] and second["total"] == "326.00"
    last = client.put(url, headers=headers, json={"product_id": "product-jbl", "quantity": 1}).json()
    assert last["total"] == "227.00"
    assert {item["product_id"]: item["quantity"] for item in last["items"]} == {
        "product-jbl": 1, "product-sony": 1,
    }


def test_bank_authorization_replay_limits_and_bad_evidence(client):
    session, _, review = shop(client)
    result = decide(client, session, review).json()
    assert result["order"]["status"] == "completed"
    with SessionLocal() as db:
        payment_mandate = db.get(WalletReview, review["review_id"]).signed_mandates[1]
    request = {"payment_mandate": payment_mandate, "account_id": "account-demo",
               "idempotency_key": f"authorize-{review['review_id']}"}
    headers = {**WALLET, **trace(session)}
    assert client.post("/api/bank/authorize", json=request).status_code == 403
    replay = client.post("/api/bank/authorize", headers=headers, json=request).json()
    assert replay["outcome"] == "approved" and replay["replayed"] is True
    conflicting = {**payment_mandate, "signature": "bad"}
    conflict = client.post("/api/bank/authorize", headers=headers, json={**request, "payment_mandate": conflicting})
    assert conflict.status_code == 409 and conflict.json()["code"] == "idempotency_conflict"
    invalid = client.post("/api/bank/authorize", headers=headers,
                          json={**request, "payment_mandate": conflicting, "idempotency_key": "separate-invalid"}).json()
    assert invalid["outcome"] == "rejected" and invalid["reason"] == "invalid_mandate"
    used = client.post("/api/bank/authorize", headers=headers, json={**request, "idempotency_key": "different-valid"}).json()
    assert used["outcome"] == "rejected" and used["reason"] == "mandate_already_used"
    assert len(client.get("/api/bank/ledger").json()) == 1

    payment = {key: value for key, value in replay.items() if key != "replayed"}
    assert client.post("/api/wallet/payment-results", headers=headers, json=payment).json()["replayed"] is True
    assert client.post("/api/merchant/payment-results", headers=headers, json=payment).json()["replayed"] is True
    assert client.post("/api/merchant/payment-results", headers=headers,
                       json={**payment, "amount": "129.00"}).json()["code"] == "payment_evidence_conflict"


def test_daily_limit_counts_only_approved_debits_for_current_utc_day(client):
    assert client.post("/api/admin/scenarios/G", headers=ADMIN).status_code == 200
    first, _, review = shop(client, "product-jbl")
    assert decide(client, first, review).json()["payment_outcome"] == "approved"
    second, _, review = shop(client, "product-keyboard", "keyboard")
    declined = decide(client, second, review).json()
    assert declined["payment_outcome"] == "declined"
    assert declined["order"]["reason"] == "daily_limit_exceeded"
    assert len(client.get("/api/bank/ledger").json()) == 1
    with SessionLocal.begin() as db:
        first_payment = db.scalar(select(BankAuthorization).where(BankAuthorization.outcome == "approved"))
        first_payment.created_at = now_utc() - timedelta(days=1)
    third, _, review = shop(client, "product-keyboard", "keyboard")
    assert decide(client, third, review).json()["payment_outcome"] == "approved"
    assert len(client.get("/api/bank/ledger").json()) == 2


def test_audit_requires_credentials_filters_and_redacts(client):
    headers = {**SHOPPING, "X-Trace-Id": "trace_audit_test"}
    submission = {"trace_id": "trace_audit_test", "component": "shopping-agent",
                  "event_type": "shopping.session.created", "outcome": "success",
                  "details": {"nested": [{"api_token": "test-sensitive", "kept": "visible"}], "signed_mandate": {}}}
    assert client.get("/api/audit/events").status_code == 403
    assert client.post("/api/audit/events", json=submission).status_code == 403
    assert client.post("/api/audit/events", headers=headers, json={**submission, "event_type": "unknown"}).status_code == 422
    assert client.post("/api/audit/events", headers=headers, json={**submission, "trace_id": "trace_wrong"}).status_code == 422
    posted = client.post("/api/audit/events", headers=headers, json=submission)
    assert posted.status_code == 202 and posted.json() == {"accepted": True}
    events = client.get("/api/audit/events?trace_id=trace_audit_test", headers=ADMIN).json()
    assert len(events) == 1 and events[0]["details"] == {"nested": [{"kept": "visible"}]}


def test_health_probes_have_real_readiness_and_timeout(client, monkeypatch):
    from app.routers import audit

    assert client.get("/api/audit/health").status_code == 403
    for name, component in (("shopping", "shopping-agent"), ("merchant", "merchant"), ("wallet", "secure-wallet"),
                            ("bank", "mock-bank"), ("audit/health/self", "audit")):
        path = f"/api/{name}" if name.endswith("/self") else f"/api/{name}/health"
        assert client.get(path, headers=AUDIT).json() == {"component": component, "status": "healthy"}
    health = client.get("/api/audit/health", headers=ADMIN).json()
    assert len(health) == 5 and all(item["response_time_ms"] >= 0 for item in health.values())
    from time import sleep

    def slow_probe(_):
        sleep(0.05)
        return {"status": "healthy", "response_time_ms": 50}

    monkeypatch.setattr(audit, "PROBE_TIMEOUT", 0.005)
    monkeypatch.setattr(audit, "probe", slow_probe)
    timed_out = client.get("/api/audit/health", headers=ADMIN).json()
    assert all(item["status"] == "unavailable" for item in timed_out.values())


def test_existing_account_database_is_upgraded_without_losing_rows(tmp_path, monkeypatch):
    from sqlalchemy import create_engine, text

    from app import database

    engine = create_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    monkeypatch.setattr(database, "engine", engine)
    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE accounts (id VARCHAR(40) PRIMARY KEY, balance NUMERIC(12,2))"))
            connection.execute(text("INSERT INTO accounts (id, balance) VALUES ('existing', 128.00)"))
        database.initialize_database()
        database.initialize_database()
        with engine.connect() as connection:
            assert connection.execute(text("SELECT id, balance, daily_limit FROM accounts")).one() == ("existing", 128, 500)
    finally:
        engine.dispose()
