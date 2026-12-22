"""Exercise Audit rules directly with a disposable SQLite database."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.demo_data import DEMO_ACCOUNT_ID, DEMO_PRODUCT_ID, seed
from app.models import Account, AuditEvent, Base, Product
from app.services import audit_service


@pytest.fixture
def db(monkeypatch):
    """Yield a seeded session and dispose of its in-memory database after the test."""
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine, autoflush=False) as session:
            seed(session)
            yield session
    finally:
        engine.dispose()


def record_event(db, trace_id, component, event_type, outcome, *, details=None, transaction_id=None):
    """Record and flush an event so it can be queried by the test."""
    result = audit_service.record_event(
        db,
        caller=component,
        component=component,
        event_type=event_type,
        outcome=outcome,
        trace_id=trace_id,
        header_trace_id=trace_id,
        details=details or {},
        transaction_id=transaction_id,
    )
    db.flush()
    return result


def test_record_event_redacts_sensitive_details_before_storage(db):
    """Keep public evidence and remove nested credential fields at the write boundary."""
    accepted = record_event(
        db,
        "trace_redaction",
        "mock-bank",
        "payment.authorization",
        "declined",
        details={
            "signature": "test value",
            "reason": "insufficient_funds",
            "checks": [{"api_key": "test value", "status": "declined"}],
        },
    )

    assert accepted == {"accepted": True}
    assert audit_service.list_events(db, trace_id="trace_redaction")[0]["details"] == {
        "checks": [{"status": "declined"}],
        "reason": "insufficient_funds",
    }


def test_list_events_filters_trace_transaction_component_and_outcome(db):
    """Apply filters individually and together while preserving newest-first trace ordering."""
    record_event(db, "trace_a", "shopping-agent", "shopping.session.created", "success")
    record_event(db, "trace_a", "mock-bank", "payment.authorization", "declined", transaction_id="payment_a")
    record_event(db, "trace_b", "mock-bank", "payment.authorization", "approved", transaction_id="payment_b")

    trace_events = audit_service.list_events(db, trace_id="trace_a")
    assert [event["component"] for event in trace_events] == ["mock-bank", "shopping-agent"]
    assert audit_service.list_events(db, trace_id="trace_a", limit=1) == trace_events[:1]
    assert audit_service.list_events(db, transaction_id="payment_a") == trace_events[:1]
    assert [event["trace_id"] for event in audit_service.list_events(db, component="mock-bank")] == [
        "trace_b",
        "trace_a",
    ]
    assert audit_service.list_events(db, outcome="declined") == trace_events[:1]
    assert (
        audit_service.list_events(db, trace_id="trace_a", component="mock-bank", outcome="declined")
        == (trace_events[:1])
    )
    assert audit_service.list_events(db, trace_id="trace_b", outcome="declined") == []


def test_timeline_returns_two_events_with_the_same_timestamp(db):
    """Keep a deterministic timeline when two events share a timestamp."""
    first = AuditEvent(
        id="evt_a", trace_id="trace_tie", component="audit", event_type="admin.reset", outcome="success"
    )
    db.add(first)
    db.flush()
    db.add(
        AuditEvent(
            id="evt_b",
            trace_id=first.trace_id,
            component=first.component,
            event_type=first.event_type,
            outcome=first.outcome,
            created_at=first.created_at,
        )
    )
    db.flush()

    assert [event["id"] for event in audit_service.list_events(db, trace_id=first.trace_id)] == [
        "evt_b",
        "evt_a",
    ]


def test_timeline_uses_sqlite_insertion_order_when_timestamps_overlap(db):
    """Keep insertion order when random IDs and clock readings disagree with it."""
    fixed_time = datetime(2030, 1, 1, tzinfo=UTC)
    trace_id = "trace_insertion_order"
    event_ids = ["evt_q", "evt_z", "evt_a", "evt_m"]
    for index, event_id in enumerate(event_ids):
        db.add(
            AuditEvent(
                id=event_id,
                trace_id=trace_id,
                component="audit",
                event_type="admin.reset",
                outcome="success",
                # A prior session can advance its last event beyond the next session's clock reading.
                created_at=fixed_time + timedelta(microseconds=int(index == 0)),
            )
        )
    db.flush()

    events = audit_service.list_events(db, trace_id=trace_id)
    assert [event["id"] for event in events] == event_ids[::-1]
    assert audit_service.list_events(db, trace_id=trace_id, limit=2) == events[:2]
    assert audit_service.list_events(db, trace_id=trace_id) == events


@pytest.mark.parametrize(
    ("filters", "detail"),
    [
        ({"component": "unknown"}, "component"),
        ({"outcome": "unknown"}, "outcome"),
        ({"trace_id": " "}, "Trace ID"),
        ({"transaction_id": "oversized_" * 5}, "Transaction ID"),
        ({"limit": 0}, "Limit"),
        ({"limit": 501}, "Limit"),
    ],
)
def test_invalid_event_filters_raise_a_domain_error(db, filters, detail):
    """Return a clear validation failure for unsupported or out-of-range filters."""
    with pytest.raises(audit_service.AuditError, match=detail) as error:
        audit_service.list_events(db, **filters)

    assert error.value.status_code == 422
    assert error.value.code == "invalid_input"


@pytest.mark.parametrize(
    ("code", "balance", "payment_limit", "daily_limit", "stock", "label"),
    [
        ("A", "500.00", "250.00", "500.00", 12, "Happy path"),
        ("B", "40.00", "250.00", "500.00", 12, "Insufficient funds"),
        ("C", "500.00", "50.00", "500.00", 12, "Payment limit exceeded"),
        ("D", "500.00", "250.00", "500.00", 0, "Out of stock"),
        ("E", "500.00", "250.00", "500.00", 12, "Idempotency replay"),
        ("F", "500.00", "250.00", "500.00", 12, "Conflicting idempotency request"),
        ("G", "500.00", "250.00", "100.00", 12, "Daily limit exceeded"),
    ],
)
def test_prepare_scenario_sets_balance_limits_and_stock(
    db, code, balance, payment_limit, daily_limit, stock, label
):
    """Apply every preset's exact values over an already modified fixture."""
    account = db.get(Account, DEMO_ACCOUNT_ID)
    product = db.get(Product, DEMO_PRODUCT_ID)
    account.balance = account.payment_limit = account.daily_limit = Decimal("1.00")
    product.stock = 1

    assert audit_service.prepare_scenario(db, code, "trace_prepare") == {
        "scenario": code,
        "label": label,
        "prepared": True,
    }
    db.flush()
    db.expire_all()

    assert account.balance == Decimal(balance)
    assert account.payment_limit == Decimal(payment_limit)
    assert account.daily_limit == Decimal(daily_limit)
    assert product.stock == stock
    assert audit_service.list_events(db, trace_id="trace_prepare")[0]["details"] == {"scenario": code}


def test_unknown_scenario_is_rejected_without_recording_an_event(db):
    """Reject unsupported codes with the existing error and leave no audit event."""
    with pytest.raises(audit_service.AuditError, match="Scenario must be A–G") as error:
        audit_service.prepare_scenario(db, "Z", "trace_unknown")

    assert error.value.status_code == 404
    assert error.value.code == "not_found"
    db.flush()
    assert audit_service.list_events(db, trace_id="trace_unknown") == []


def test_reset_all_restores_scenario_a(db):
    """Restore the happy-path balance, both limits, and Sony stock after another preset."""
    audit_service.prepare_scenario(db, "G", "trace_before_reset")
    db.get(Account, DEMO_ACCOUNT_ID).balance = Decimal("40.00")
    db.get(Account, DEMO_ACCOUNT_ID).payment_limit = Decimal("50.00")
    db.get(Product, DEMO_PRODUCT_ID).stock = 0
    db.flush()

    assert audit_service.reset_all(db, "trace_reset") == {"reset": True, "scenario": "A-happy-path-ready"}
    db.flush()

    account = db.get(Account, DEMO_ACCOUNT_ID)
    assert account.balance == Decimal("500.00")
    assert account.payment_limit == Decimal("250.00")
    assert account.daily_limit == Decimal("500.00")
    assert db.get(Product, DEMO_PRODUCT_ID).stock == 12
    events = audit_service.list_events(db)
    assert [(event["event_type"], event["trace_id"], event["details"]) for event in events] == [
        ("admin.reset", "trace_reset", {"component": "all"})
    ]
