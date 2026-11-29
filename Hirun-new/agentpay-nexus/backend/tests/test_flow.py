import os
from datetime import timedelta
from pathlib import Path

TEST_DB = Path(__file__).with_name("test_agentpay.db")
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["ADMIN_TOKEN"] = "test-admin"
os.environ["AUDIT_TOKEN"] = "test-auditor"
AUDITOR = {"X-Audit-Token": "test-auditor"}
ADMIN = {"X-Admin-Token": "test-admin"}

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def create_checkout(client: TestClient, product_id: str = "product-sony") -> dict:
    session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 200, "constraints": {}}).json()
    cart_response = client.post("/api/merchant/carts", json={"session_id": session["id"], "product_id": product_id, "quantity": 1})
    assert cart_response.status_code == 201
    return client.post(f"/api/merchant/checkouts/{cart_response.json()['id']}").json()


def build_approved_checkout(client: TestClient, product_id: str = "product-sony", verify_with_merchant: bool = True, credential_id: str = "credential-demo") -> tuple[str, str]:
    checkout = create_checkout(client, product_id)
    prepared = client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents")
    assert prepared.status_code == 201
    approval = client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": credential_id})
    assert approval.status_code == 200, approval.text
    if verify_with_merchant:
        assert client.post(f"/api/shopping/checkouts/{checkout['id']}/checkout-mandate").status_code == 200
    payment_mandate = next(row for row in approval.json()["mandates"] if row["type"] == "PaymentMandate")
    return checkout["id"], payment_mandate["id"]


def test_connected_flow_is_idempotent_and_completes_order_once():
    with TestClient(app, headers=AUDITOR) as client:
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
    with TestClient(app, headers=AUDITOR) as client:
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
    with TestClient(app, headers=AUDITOR) as client:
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
    with TestClient(app, headers=AUDITOR) as client:
        assert client.post("/api/admin/reset-all").status_code == 403



def test_rejected_checkout_cannot_be_approved_later():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "test-admin"})
        session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 200, "constraints": {}}).json()
        cart = client.post("/api/merchant/carts", json={"session_id": session["id"], "product_id": "product-jbl", "quantity": 1}).json()
        checkout = client.post(f"/api/merchant/checkouts/{cart['id']}").json()
        assert client.post(f"/api/wallet/reviews/{checkout['id']}/reject", json={}).json()["status"] == "rejected"

        late_approval = client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": "credential-demo"})
        assert late_approval.status_code == 409
        assert client.get("/api/wallet/mandates").json() == []
        events = client.get("/api/audit/events?component=secure-wallet&outcome=failure").json()
        assert any(event["event_type"] == "checkout.approval" for event in events)


def test_payment_mandate_is_single_use_after_a_decline():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "test-admin"})
        client.post("/api/admin/scenarios/B", headers={"X-Admin-Token": "test-admin"})
        _, mandate_id = build_approved_checkout(client)
        declined = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "single-use-first-1"})
        assert declined.json()["outcome"] == "declined"

        client.post("/api/admin/scenarios/A", headers={"X-Admin-Token": "test-admin"})
        retry = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "single-use-second-1"})
        assert retry.status_code == 409
        assert client.get("/api/bank/ledger").json() == []
        assert len(client.get("/api/bank/transactions").json()) == 1
        # The same key still replays the recorded decline.
        replay = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "single-use-first-1"})
        assert replay.json()["replayed"] is True and replay.json()["outcome"] == "declined"
        events = client.get("/api/audit/events?component=mock-bank&outcome=failure").json()
        assert any(event["event_type"] == "payment.mandate_already_used" for event in events)


def test_admin_actions_are_audited_including_denied_attempts():
    with TestClient(app, headers=AUDITOR) as client:
        headers = {"X-Admin-Token": "test-admin"}
        client.post("/api/admin/reset/merchant", headers=headers)
        client.post("/api/admin/reset-all", headers=headers)
        client.post("/api/admin/scenarios/C", headers=headers)
        client.post("/api/admin/prepare/merchant", headers=headers)
        client.post("/api/admin/reset-all", headers={"X-Admin-Token": "wrong-token"})

        events = client.get("/api/audit/events?component=admin").json()
        types = {event["event_type"] for event in events}
        assert {"admin.component.reset", "admin.reset_all", "admin.scenario.prepared", "admin.fixture.prepared", "admin.access.denied"} <= types
        assert any(event["event_type"] == "admin.access.denied" and event["outcome"] == "rejected" for event in events)


def test_audit_history_survives_data_resets():
    with TestClient(app, headers=AUDITOR) as client:
        headers = {"X-Admin-Token": "test-admin"}
        client.post("/api/admin/reset-all", headers=headers)
        _, mandate_id = build_approved_checkout(client)
        payment = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "survives-reset-01"}).json()
        before = {event["id"] for event in client.get("/api/audit/events?limit=500").json()}

        client.post("/api/admin/reset-all", headers=headers)
        client.post("/api/admin/reset/mock-bank", headers=headers)

        after = {event["id"] for event in client.get("/api/audit/events?limit=500").json()}
        assert before <= after
        assert client.get(f"/api/audit/events?transaction_id={payment['id']}").json()
        assert client.get("/api/bank/transactions").json() == []


def test_audit_store_cannot_be_reset_or_modified():
    from sqlalchemy import delete, update

    from app.database import SessionLocal
    from app.models import AuditEvent, AuditImmutableError

    with TestClient(app, headers=AUDITOR) as client:
        headers = {"X-Admin-Token": "test-admin"}
        client.post("/api/admin/prepare/audit", headers=headers)
        count = len(client.get("/api/audit/events?limit=500").json())

        refused = client.post("/api/admin/reset/audit", headers=headers)
        assert refused.status_code == 409
        events = client.get("/api/audit/events?limit=500").json()
        assert len(events) == count + 1
        assert any(event["event_type"] == "admin.audit.reset_refused" for event in events)

    with SessionLocal() as db:
        row = db.query(AuditEvent).first()
        for attempt in (
            lambda: db.execute(delete(AuditEvent)),
            lambda: db.execute(update(AuditEvent).values(outcome="tampered")),
        ):
            try:
                attempt()
                raise AssertionError("bulk change to audit_events was allowed")
            except AuditImmutableError:
                db.rollback()
        row = db.query(AuditEvent).first()
        row.outcome = "tampered"
        try:
            db.commit()
            raise AssertionError("row update to audit_events was allowed")
        except AuditImmutableError:
            db.rollback()
        db.delete(db.query(AuditEvent).first())
        try:
            db.commit()
            raise AssertionError("row delete from audit_events was allowed")
        except AuditImmutableError:
            db.rollback()


# ---------------------------------------------------------------------------
# Code vs UML alignment tests
# ---------------------------------------------------------------------------
def test_agent_interprets_request_searches_and_asks_for_clarification():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        unclear = client.post("/api/shopping/sessions", json={"query": "please find the best one", "budget": 150})
        assert unclear.status_code == 422
        session = client.post("/api/shopping/sessions", json={"query": "wireless noise cancelling headphones", "budget": 150}).json()
        assert session["constraints"]["keywords"] == ["wireless", "noise", "cancelling", "headphones"]
        ids = [product["id"] for product in session["products"]]
        assert ids == ["product-sony", "product-jbl"]  # ranked by matched words; the keyboard is only "wireless", not headphones
        assert all(product["price"] <= 150 for product in session["products"])
        none = client.post("/api/shopping/sessions", json={"query": "garden hose", "budget": 150}).json()
        assert none["status"] == "no_matches" and none["products"] == []


def test_wallet_shows_exact_terms_and_requires_agent_prepared_content():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout = create_checkout(client, "product-jbl")
        review = next(row for row in client.get("/api/wallet/reviews").json() if row["id"] == checkout["id"])
        assert review["evidence_verified"] is True
        assert review["items"][0]["name"] == "JBL Tune 770NC" and review["items"][0]["quantity"] == 1
        assert review["merchant_id"] == "merchant-demo" and review["constraints"]["keywords"] == ["headphones"] and review["budget"] == 200
        early = client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": "credential-demo"})
        assert early.status_code == 409 and "Shopping Agent" in early.json()["detail"]


def test_wallet_rejects_tampered_checkout_evidence():
    from app.database import SessionLocal
    from app.models import Checkout as CheckoutRow

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout = create_checkout(client, "product-jbl")
        client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents")
        with SessionLocal() as db:
            db.get(CheckoutRow, checkout["id"]).total = 1
            db.commit()
        approval = client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": "credential-demo"})
        assert approval.status_code == 409 and "invalid" in approval.json()["detail"]
        assert client.get("/api/wallet/mandates").json() == []


def test_bank_requires_merchant_verified_checkout_mandate_and_creates_no_transaction():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        _, mandate_id = build_approved_checkout(client, "product-jbl", verify_with_merchant=False)
        result = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "unverified-cm-01"})
        assert result.status_code == 422 and "checkout_mandate_not_verified" in result.json()["detail"]
        assert client.get("/api/bank/transactions").json() == []
        events = client.get("/api/audit/events?component=mock-bank").json()
        assert any(event["event_type"] == "payment.evidence.rejected" for event in events)


def test_bank_rejects_expired_mandate(monkeypatch):
    import app.main as main_module

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        _, mandate_id = build_approved_checkout(client, "product-jbl")
        later = main_module.now_utc() + timedelta(minutes=30)
        monkeypatch.setattr(main_module, "now_utc", lambda: later)
        result = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "expired-mandate-1"})
        assert result.status_code == 422 and "mandate_expired" in result.json()["detail"]
        assert client.get("/api/bank/ledger").json() == []


def test_bank_rejects_credential_not_owned_by_account():
    from decimal import Decimal

    from app.database import SessionLocal
    from app.models import Account as AccountRow, MockCredential

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        with SessionLocal() as db:
            db.add(AccountRow(id="account-other", owner_id="shopper-demo", masked_number="•••• 1111", balance=Decimal("500"), payment_limit=Decimal("250")))
            db.flush()
            db.add(MockCredential(id="credential-other", owner_id="shopper-demo", account_id="account-other", label="Other", masked_value="•••• 0000"))
            db.commit()
        _, mandate_id = build_approved_checkout(client, "product-jbl", credential_id="credential-other")
        result = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "not-owned-cred-1"})
        assert result.status_code == 422 and "credential_not_owned" in result.json()["detail"]


def test_bank_daily_limit_is_enforced():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        client.post("/api/admin/scenarios/G", headers=ADMIN)
        _, mandate_id = build_approved_checkout(client, "product-jbl")
        result = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "daily-limit-001"}).json()
        assert result["outcome"] == "declined" and result["reason"] == "daily_limit_exceeded"


def test_wallet_submits_payment_and_forwards_result_to_merchant():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout_id, mandate_id = build_approved_checkout(client, "product-jbl")
        result = client.post("/api/wallet/payments", json={"payment_mandate_id": mandate_id, "idempotency_key": f"pay-{mandate_id}"}).json()
        assert result["payment"]["outcome"] == "approved" and result["payment"]["currency"] == "USD"
        assert result["order"]["status"] == "completed" and result["forward_error"] is None
        again = client.post("/api/wallet/payments", json={"payment_mandate_id": mandate_id, "idempotency_key": f"pay-{mandate_id}"}).json()
        assert again["payment"]["replayed"] is True and again["order"]["replayed"] is True
        assert len(client.get("/api/merchant/orders").json()) == 1
        assert len(client.get("/api/bank/ledger").json()) == 1


def test_merchant_rejects_payment_result_that_does_not_match_checkout():
    from decimal import Decimal

    from app.database import SessionLocal
    from app.models import PaymentTransaction

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        _, mandate_id = build_approved_checkout(client, "product-jbl")
        payment = client.post("/api/bank/authorize", json={"payment_mandate_id": mandate_id, "account_id": "account-demo", "idempotency_key": "mismatch-result-1"}).json()
        with SessionLocal() as db:
            db.get(PaymentTransaction, payment["id"]).amount = Decimal("1.00")
            db.commit()
        result = client.post("/api/merchant/orders/complete", json={"transaction_id": payment["id"]})
        assert result.status_code == 409 and "amount_or_currency_mismatch" in result.json()["detail"]
        assert client.get("/api/merchant/orders").json() == []


def test_audit_events_have_actor_session_and_nested_redaction():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 200}).json()
        events = client.get(f"/api/audit/events?trace_id={session['trace_id']}").json()
        assert events and all(event["session_id"] == session["id"] for event in events)
        assert any(event["actor_id"] == "shopper-demo" for event in events)
        client.post("/api/audit/events", json={"trace_id": session["trace_id"], "component": "merchant", "event_type": "test.nested", "outcome": "success", "details": {"outer": {"signature": "abc", "items": [{"api_token": "x", "ok": 1}]}}})
        nested = client.get(f"/api/audit/events?trace_id={session['trace_id']}&component=merchant").json()[0]["details"]
        assert nested == {"outer": {"signature": "[redacted]", "items": [{"api_token": "[redacted]", "ok": 1}]}}


def test_audit_search_requires_role_and_denials_are_recorded():
    with TestClient(app) as client:
        assert client.get("/api/audit/events").status_code == 403
        events = client.get("/api/audit/events?component=audit", headers=AUDITOR).json()
        assert any(event["event_type"] == "audit.search.denied" and event["outcome"] == "rejected" for event in events)


def test_health_monitor_reports_status_latency_and_check_time():
    with TestClient(app) as client:
        health = client.get("/api/health").json()
        assert set(health) == {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
        for value in health.values():
            assert value["status"] == "healthy" and value["latency_ms"] >= 0 and value["checked_at"]


# ---------------------------------------------------------------------------
# Choreo deployment readiness
# ---------------------------------------------------------------------------
def test_liveness_and_readiness_probes():
    with TestClient(app) as client:
        live = client.get("/healthz")
        assert live.status_code == 200 and live.json() == {"status": "ok"}
        ready = client.get("/readyz")
        assert ready.status_code == 200 and ready.json()["status"] == "ready"


def test_database_url_accepts_choreo_postgres_urls():
    from app.database import normalize_database_url

    assert normalize_database_url("postgres://u:p@db.example:5432/defaultdb?sslmode=require") == "postgresql+psycopg://u:p@db.example:5432/defaultdb?sslmode=require"
    assert normalize_database_url("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_database_url("postgresql+psycopg://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_database_url("sqlite:////tmp/agentpay.db") == "sqlite:////tmp/agentpay.db"


def test_committed_openapi_matches_the_api():
    import yaml

    from app.openapi_export import choreo_openapi

    committed = yaml.safe_load((Path(__file__).parents[1] / "openapi.yaml").read_text())
    assert committed == choreo_openapi(), "Run `python -m app.openapi_export` to refresh backend/openapi.yaml"
    assert "/shopping/sessions" in committed["paths"] and not any(path.startswith("/api") for path in committed["paths"])
    assert committed["openapi"] == "3.0.3" and "'type': 'null'" not in str(committed)
    try:
        from openapi_spec_validator import validate
    except ImportError:  # optional dev dependency
        return
    validate(committed)


# ---------------------------------------------------------------------------
# Shopping Agent: request reading, follow-ups and suggestions
# ---------------------------------------------------------------------------
def test_agent_reads_price_words_sort_quantity_and_synonyms():
    from app.shopping_agent.intent import parse_request

    intent = parse_request("Two pairs of wireless headphones for my mum under $300")
    assert intent.keywords == ["wireless", "headphones"] and intent.max_price == 300 and intent.quantity == 2
    assert parse_request("cheapest keyboard").sort == "price_low"
    assert parse_request("premium headphones").sort == "price_high"
    above = parse_request("headphones above $100")
    assert above.min_price == 100 and above.max_price is None
    assert parse_request("headphones 120 dollars").max_price == 120
    assert "earphone" in parse_request("headphones").search_words
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        earphones = client.post("/api/shopping/sessions", json={"query": "earphones", "budget": 150}).json()
        assert {product["id"] for product in earphones["products"]} == {"product-sony", "product-jbl"}  # synonym of headphones
        cheap = client.post("/api/shopping/sessions", json={"query": "cheapest headphones", "budget": 300}).json()
        assert [product["id"] for product in cheap["products"]] == ["product-jbl", "product-sony"]
        pair = client.post("/api/shopping/sessions", json={"query": "2 headphones", "budget": 220}).json()
        assert pair["quantity"] == 2 and [product["id"] for product in pair["products"]] == ["product-jbl"]  # 2 x $128 > $220
        limited = client.post("/api/shopping/sessions", json={"query": "headphones under $110", "budget": 500}).json()
        assert [product["id"] for product in limited["products"]] == ["product-jbl"]


def test_agent_suggests_closest_match_or_what_is_sold():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        over = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 50}).json()
        assert over["status"] == "no_matches" and over["suggestion"]["reason"] == "closest_match"
        assert over["suggestion"]["product_id"] == "product-jbl" and over["suggestion"]["budget_needed"] == 99
        unknown = client.post("/api/shopping/sessions", json={"query": "garden hose", "budget": 150}).json()
        assert unknown["suggestion"]["reason"] == "not_sold" and len(unknown["suggestion"]["examples"]) == 3


def test_agent_refines_the_last_search_with_follow_ups():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        session = client.post("/api/shopping/sessions", json={"query": "wireless noise cancelling headphones", "budget": 150}).json()
        assert [product["id"] for product in session["products"]] == ["product-sony", "product-jbl"]
        refine = lambda message: client.post(f"/api/shopping/sessions/{session['id']}/refine", json={"message": message})
        cheaper = refine("cheaper").json()
        assert cheaper["refined"] is True and [product["id"] for product in cheaper["products"]] == ["product-jbl"]
        reset = refine("any price").json()
        assert len(reset["products"]) == 2
        only = refine("only sony").json()
        assert [product["id"] for product in only["products"]] == ["product-sony"]
        assert refine("make it 2").json()["quantity"] == 2
        assert refine("keyboard under $100").json() == {"refined": False}  # a new request, not a refinement
        steps = [row["step"] for row in client.get(f"/api/shopping/sessions/{session['id']}/progress").json()]
        assert steps.count("refined") >= 3
        events = client.get("/api/audit/events", params={"trace_id": session["trace_id"]}).json()
        assert any(event["event_type"] == "shopping.request.refined" for event in events)
        create_cart = client.post("/api/merchant/carts", json={"session_id": session["id"], "product_id": "product-jbl", "quantity": 1})
        checkout = client.post(f"/api/merchant/checkouts/{create_cart.json()['id']}").json()
        assert checkout["status"] == "pending_approval"
        late = refine("cheaper")
        assert late.status_code == 409  # already handed to checkout


# ---------------------------------------------------------------------------
# Shopping Agent: live progress stream (Server-Sent Events)
# ---------------------------------------------------------------------------
def read_events(client: TestClient, session_id: str, **headers) -> list[tuple[str | None, str, dict]]:
    import json

    events, event_id, name = [], None, None
    with client.stream("GET", f"/api/shopping/sessions/{session_id}/events", params={"timeout": 1}, headers=headers) as response:
        assert response.status_code == 200 and response.headers["content-type"].startswith("text/event-stream")
        for line in response.iter_lines():
            if line.startswith("id: "):
                event_id = line[4:]
            elif line.startswith("event: "):
                name = line[7:]
            elif line.startswith("data: "):
                events.append((event_id, name, json.loads(line[6:])))
                event_id = name = None
    return events


def test_progress_stream_sends_every_step_and_ends_when_the_order_completes():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout_id, mandate_id = build_approved_checkout(client, "product-jbl")
        client.post("/api/wallet/payments", json={"payment_mandate_id": mandate_id, "idempotency_key": f"stream-{mandate_id}"})
        session_id = next(row for row in client.get("/api/merchant/checkouts").json() if row["id"] == checkout_id)["session_id"]
        events = read_events(client, session_id)
        steps = [data["step"] for _, name, data in events if name == "progress"]
        assert steps == [row["step"] for row in client.get(f"/api/shopping/sessions/{session_id}/progress").json()]
        assert steps[0] == "catalogue_search" and steps[-1] == "order_completed"
        assert [event_id for event_id, name, _ in events if name == "progress"] == [str(i) for i in range(1, len(steps) + 1)]
        assert events[-1][1:] == ("end", {"status": "completed"})
        # A browser that reconnects with Last-Event-ID only receives the steps it missed.
        resumed = read_events(client, session_id, **{"Last-Event-ID": str(len(steps) - 1)})
        assert [data["step"] for _, name, data in resumed if name == "progress"] == ["order_completed"]


def test_progress_stream_times_out_for_an_open_session_and_rejects_unknown_ones():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 150}).json()
        events = read_events(client, session["id"])
        assert [name for _, name, _ in events] == ["progress", "status", "timeout"]
        assert client.get("/api/shopping/sessions/session_unknown/events").status_code == 404


# ---------------------------------------------------------------------------
# Shopping Agent: optional AI request reading (Claude), with the rules as fallback.
# Claude is never called for real in tests: a mock HTTP transport plays the Anthropic API.
# ---------------------------------------------------------------------------
def ai_client(reply=None, *, status: int = 200, stop_reason: str = "end_turn", raw_text: str | None = None, timeout: bool = False):
    import json

    import anthropic
    import httpx2

    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        if timeout:
            raise httpx2.ReadTimeout("timed out", request=request)
        if status != 200:
            return httpx2.Response(status, json={"type": "error", "error": {"type": "api_error", "message": "boom"}})
        text = raw_text if raw_text is not None else json.dumps(reply)
        return httpx2.Response(200, json={
            "id": "msg_test", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
            "content": [{"type": "text", "text": text}] if stop_reason != "refusal" else [],
            "stop_reason": stop_reason, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 20},
        })

    client = anthropic.Anthropic(api_key="test-key", max_retries=0, http_client=httpx2.Client(transport=httpx2.MockTransport(handler)))
    return client, calls


def with_ai(client):
    from app.shopping_agent import llm_intent

    llm_intent.LLM_PROVIDER = "anthropic"
    llm_intent.set_client(client)


def without_ai():
    from app.shopping_agent import llm_intent

    llm_intent.LLM_PROVIDER = "off"
    llm_intent.set_client(None)


GOOD_READING = {"product_words": ["Wireless", "headphones"], "max_price": 130, "min_price": None, "sort": "price_low", "quantity": 1, "is_product_request": True}


def test_ai_reading_is_off_by_default_and_the_rules_are_used():
    without_ai()
    with TestClient(app, headers=AUDITOR) as client:
        session = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 150}).json()
        assert session["constraints"]["interpreter"] == "rules" and session["constraints"]["interpreter_note"] is None


def test_ai_reading_drives_the_search_when_enabled():
    fake, calls = ai_client(GOOD_READING)
    with_ai(fake)
    try:
        with TestClient(app, headers=AUDITOR) as client:
            client.post("/api/admin/reset-all", headers=ADMIN)
            session = client.post("/api/shopping/sessions", json={"query": "something wireless to listen to music, cheap please, max 130", "budget": 150}).json()
            assert session["constraints"]["interpreter"] == "ai"
            assert session["constraints"]["keywords"] == ["wireless", "headphones"] and session["constraints"]["max_price"] == "130.00"
            assert [product["id"] for product in session["products"]] == ["product-sony"]  # the wireless headphones up to $130
            request = calls[0]
            assert request["model"] == "claude-opus-5-5" and request["output_config"]["effort"] == "low"
            assert request["output_config"]["format"]["type"] == "json_schema" and request["fallbacks"] == "default"
            assert request["messages"] == [{"role": "user", "content": "something wireless to listen to music, cheap please, max 130"}]
    finally:
        without_ai()


def test_ai_problems_fall_back_to_the_rules():
    cases = {
        "AI error 500": ai_client(status=500),
        "AI timed out": ai_client(timeout=True),
        "AI declined": ai_client(stop_reason="refusal"),
        "AI unavailable": ai_client(raw_text="not json"),
        "AI found no product words": ai_client({**GOOD_READING, "product_words": [], "is_product_request": False}),
    }
    try:
        with TestClient(app, headers=AUDITOR) as client:
            for note, (fake, _) in cases.items():
                with_ai(fake)
                session = client.post("/api/shopping/sessions", json={"query": "noise cancelling headphones", "budget": 150}).json()
                assert session["constraints"]["interpreter"] == "rules", note
                assert session["constraints"]["interpreter_note"] == note
                assert session["constraints"]["keywords"] == ["noise", "cancelling", "headphones"]
    finally:
        without_ai()


def test_ai_answer_is_validated_before_use():
    from app.shopping_agent.intent import parse_request
    from app.shopping_agent.llm_intent import RequestReading, to_intent

    odd = RequestReading(product_words=["Sony!!", "the", "  ", "wh-1000"], max_price=-5, min_price=500, sort="price_high", quantity=99, is_product_request=True)
    intent = to_intent(odd, parse_request("sony"))
    assert intent.keywords == ["sony", "wh"] and intent.max_price is None and intent.min_price == 500 and intent.quantity == 10
    swapped = RequestReading(product_words=["laptop"], max_price=100, min_price=200, sort="relevance", quantity=1, is_product_request=True)
    assert to_intent(swapped, parse_request("laptop")).min_price is None  # impossible range: keep the maximum only


# ---------------------------------------------------------------------------
# Shopping Agent: failure-safe rejections (FR-16) and listing
# ---------------------------------------------------------------------------
def test_agent_rejects_unknown_ids_and_wrong_states():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        assert client.post("/api/shopping/sessions/session_unknown/refine", json={"message": "cheaper"}).status_code == 404
        assert client.post("/api/shopping/checkouts/checkout_unknown/mandate-contents").status_code == 404
        assert client.post("/api/shopping/checkouts/checkout_unknown/checkout-mandate").status_code == 404
        checkout = create_checkout(client, "product-jbl")
        # No user-authorized CheckoutMandate yet: the agent refuses to relay anything to the Merchant.
        assert client.post(f"/api/shopping/checkouts/{checkout['id']}/checkout-mandate").status_code == 409
        first = client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents").json()
        again = client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents").json()
        assert [m["id"] for m in again["mandates"]] == [m["id"] for m in first["mandates"]]  # prepared once, not duplicated
        client.post(f"/api/wallet/reviews/{checkout['id']}/approve", json={"credential_id": "credential-demo"})
        late = client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents")
        assert late.status_code == 409 and "pending review" in late.json()["detail"]  # no longer pending
        sessions = client.get("/api/shopping/sessions").json()
        assert sessions[0]["id"] == checkout["session_id"] and sessions[0]["constraints"]["keywords"] == ["headphones"]


def test_agent_refuses_mandate_content_for_tampered_checkout_jwt():
    from app.database import SessionLocal
    from app.models import Checkout

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout = create_checkout(client, "product-jbl")
        with SessionLocal() as db:
            row = db.get(Checkout, checkout["id"])
            row.checkout_jwt = row.checkout_jwt[:-4] + ("AAAA" if not row.checkout_jwt.endswith("AAAA") else "BBBB")
            db.commit()
        result = client.post(f"/api/shopping/checkouts/{checkout['id']}/mandate-contents")
        assert result.status_code == 409 and "invalid" in result.json()["detail"]
        events = client.get("/api/audit/events", params={"trace_id": checkout_trace(client, checkout)}).json()
        assert any(e["event_type"] == "mandate.content.prepared" and e["outcome"] == "failure" for e in events)


def test_agent_reports_a_rejected_checkout_mandate():
    import json

    from app.database import SessionLocal
    from app.models import Mandate

    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout_id, _ = build_approved_checkout(client, "product-jbl", verify_with_merchant=False)
        with SessionLocal() as db:  # alter the signed CheckoutMandate after the shopper approved it
            mandate = db.query(Mandate).filter(Mandate.checkout_id == checkout_id, Mandate.mandate_type == "CheckoutMandate").one()
            payload = json.loads(mandate.payload_json)
            payload["total"] = "1.00"
            mandate.payload_json = json.dumps(payload, sort_keys=True)
            db.commit()
        result = client.post(f"/api/shopping/checkouts/{checkout_id}/checkout-mandate")
        assert result.status_code == 409 and "invalid_mandate_signature" in result.json()["detail"]


def checkout_trace(client: TestClient, checkout: dict) -> str:
    session_id = checkout["session_id"]
    return next(row["trace_id"] for row in client.get("/api/shopping/sessions").json() if row["id"] == session_id)


# ---------------------------------------------------------------------------
# Shopping Agent: payment progress in the timeline and the live stream (FR-03)
# ---------------------------------------------------------------------------
def session_of(client: TestClient, checkout_id: str) -> str:
    return next(row for row in client.get("/api/merchant/checkouts").json() if row["id"] == checkout_id)["session_id"]


def test_timeline_shows_an_approved_payment_before_the_order():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        checkout_id, mandate_id = build_approved_checkout(client, "product-jbl")
        client.post("/api/wallet/payments", json={"payment_mandate_id": mandate_id, "idempotency_key": f"ok-{mandate_id}"})
        steps = client.get(f"/api/shopping/sessions/{session_of(client, checkout_id)}/progress").json()
        names = [step["step"] for step in steps]
        assert names[-2:] == ["payment_approved", "order_completed"]
        assert steps[-2]["message"] == "Mock Bank approved the payment of 99.00 USD"


def test_timeline_and_stream_show_a_declined_payment():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        client.post("/api/admin/scenarios/B", headers=ADMIN)  # balance $40: the bank declines
        checkout_id, mandate_id = build_approved_checkout(client, "product-jbl")
        client.post("/api/wallet/payments", json={"payment_mandate_id": mandate_id, "idempotency_key": f"no-{mandate_id}"})
        session_id = session_of(client, checkout_id)
        steps = client.get(f"/api/shopping/sessions/{session_id}/progress").json()
        assert steps[-1]["step"] == "payment_declined"
        assert steps[-1]["message"] == "Mock Bank declined the payment of 99.00 USD: insufficient funds"
        assert "order_completed" not in [step["step"] for step in steps]
        streamed = [data["step"] for _, name, data in read_events(client, session_id) if name == "progress"]
        assert streamed == [step["step"] for step in steps]  # the stream sends the same timeline, live


def test_session_list_is_newest_first_and_limited():
    with TestClient(app, headers=AUDITOR) as client:
        client.post("/api/admin/reset-all", headers=ADMIN)
        ids = [client.post("/api/shopping/sessions", json={"query": "headphones", "budget": 150}).json()["id"] for _ in range(3)]
        assert [row["id"] for row in client.get("/api/shopping/sessions", params={"limit": 2}).json()] == ids[::-1][:2]
        assert len(client.get("/api/shopping/sessions").json()) <= 50
        assert client.get("/api/shopping/sessions", params={"limit": 0}).status_code == 422
