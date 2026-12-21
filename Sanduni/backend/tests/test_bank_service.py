"""Exercise Mock Bank payment rules directly against disposable SQLite."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from http import HTTPStatus

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.constants import DEFAULT_CURRENCY, AuthorizationStatus, MandateType
from app.models import Account, BankAuthorization, Base
from app.security import signed_mandate
from app.services import bank_service as bank

ACCOUNT = "account-demo"
TRACE = "trace_bank_service"
TODAY = datetime(2026, 12, 22, 23, 59, tzinfo=UTC)
AMOUNT = Decimal("50.00")


@pytest.fixture
def db(monkeypatch):
    """Create a fresh Bank account and fix the service clock for UTC assertions."""
    monkeypatch.setattr(bank, "now_utc", lambda: TODAY)
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add(
                Account(
                    id=ACCOUNT,
                    owner_id="shopper-demo",
                    masked_number="XXXX4242",
                    balance=Decimal("200"),
                    payment_limit=Decimal("100"),
                    daily_limit=Decimal("100"),
                )
            )
            session.commit()
            yield session
    finally:
        engine.dispose()


def evidence(label, *, amount=AMOUNT, reused=False, expired=False):
    """Create a test payment with a distinct checkout or optional evidence failure."""
    mandate_id = f"payment-{label}"
    payload = {
        "checkout_id": f"checkout-{label}",
        "checkout_hash": "a" * 64,
        "merchant_id": "merchant-demo",
        "amount": str(amount),
        "currency": DEFAULT_CURRENCY,
        "checkout_mandate_id": mandate_id if reused else f"checkout-mandate-{label}",
        "account_id": ACCOUNT,
        "expires_at": (TODAY + timedelta(minutes=-1 if expired else 10)).isoformat(),
    }
    return signed_mandate(mandate_id, MandateType.PAYMENT.value, payload)


@pytest.mark.parametrize(
    ("check", "outcome", "reason"),
    [
        (0, "rejected", "invalid_mandate"),
        (1, "rejected", "mandate_already_used"),
        (2, "declined", "account_inactive"),
        (3, "declined", "payment_limit_exceeded"),
        (4, "declined", "daily_limit_exceeded"),
        (5, "declined", "insufficient_funds"),
    ],
)
def test_first_failed_check_wins_without_a_debit(db, check, outcome, reason):
    """Fail the selected check and every later check to prove their priority."""
    account = db.get(Account, ACCOUNT)
    account.balance = Decimal("20")
    if check <= 2:
        account.status = "inactive"
    if check <= 3:
        account.payment_limit = Decimal("30")
    if check <= 4:
        account.daily_limit = Decimal("40")
    mandate = evidence("ordered", reused=check <= 1)
    if check == 0:
        mandate["signature"] = "invalid"
    result = bank.authorize(db, ACCOUNT, mandate, "ordered-payment", TRACE)
    assert (result["outcome"], result["reason"]) == (outcome, reason)
    assert account.balance == Decimal("20") and bank.list_ledger(db) == []


def test_expired_evidence_precedes_single_use(db):
    """Report expiry first when evidence also violates single use."""
    result = bank.authorize(
        db, ACCOUNT, evidence("expired", expired=True, reused=True), "expired-payment", TRACE
    )
    assert (result["outcome"], result["reason"]) == ("rejected", "mandate_expired")
    assert bank.list_ledger(db) == []


def test_used_checkout_rejects_a_second_mandate(db):
    """Reject a new signed mandate for a checkout that already has a debit."""
    first = bank.authorize(db, ACCOUNT, evidence("used"), "first-payment", TRACE)
    original = evidence("used")
    later = signed_mandate("second-mandate", MandateType.PAYMENT.value, original["payload"])
    result = bank.authorize(db, ACCOUNT, later, "second-payment", TRACE)
    assert first["outcome"] == "approved"
    assert (result["outcome"], result["reason"]) == ("rejected", "mandate_already_used")
    assert len(bank.list_ledger(db)) == 1


def test_daily_limit_resets_at_utc_midnight(db, monkeypatch):
    """Count today's approval up to midnight and allow a new payment afterwards."""
    db.get(Account, ACCOUNT).daily_limit = AMOUNT
    first = bank.authorize(db, ACCOUNT, evidence("today"), "today-payment", TRACE)
    approval = db.get(BankAuthorization, first["transaction_id"])
    approval.created_at = TODAY
    db.flush()
    assert bank.daily_spent(db, ACCOUNT) == AMOUNT
    decline = bank.authorize(db, ACCOUNT, evidence("over"), "over-limit", TRACE)
    assert decline["reason"] == "daily_limit_exceeded"

    midnight = (TODAY + timedelta(minutes=1)).astimezone(UTC)
    monkeypatch.setattr(bank, "now_utc", lambda: midnight)
    assert bank.daily_spent(db, ACCOUNT) == Decimal(0)
    tomorrow = bank.authorize(db, ACCOUNT, evidence("tomorrow"), "tomorrow-payment", TRACE)
    assert tomorrow["outcome"] == "approved"
    assert len(bank.list_ledger(db)) == 2


def test_identical_replay_returns_original_result_and_one_debit(db):
    """Repeat the same key, evidence, and trace without debiting the account again."""
    mandate = evidence("replay")
    first = bank.authorize(db, ACCOUNT, mandate, "replay-payment", TRACE)
    db.commit()
    replay = bank.authorize(db, ACCOUNT, mandate, "replay-payment", TRACE)
    assert first["outcome"] == AuthorizationStatus.APPROVED
    assert replay == {**first, "replayed": True}
    assert len(bank.list_ledger(db)) == 1
    assert db.get(Account, ACCOUNT).balance == Decimal("150")
    assert len(db.scalars(select(BankAuthorization)).all()) == 1


@pytest.mark.parametrize("changed_trace", [False, True])
def test_reusing_key_for_a_different_request_conflicts(db, changed_trace):
    """Keep the original debit when the idempotency key's evidence or trace changes."""
    original = evidence("one")
    bank.authorize(db, ACCOUNT, original, "shared-payment-key", TRACE)
    db.commit()
    updated = original if changed_trace else evidence("two")
    with pytest.raises(bank.BankError) as failure:
        bank.authorize(db, ACCOUNT, updated, "shared-payment-key", "trace_other" if changed_trace else TRACE)
    assert (failure.value.status_code, failure.value.code) == (HTTPStatus.CONFLICT, "idempotency_conflict")
    assert len(bank.list_ledger(db)) == 1


def test_malformed_direct_evidence_is_an_input_error(db):
    """Raise the standard input error for a malformed envelope without staging a debit."""
    with pytest.raises(bank.BankError) as failure:
        bank.authorize(db, ACCOUNT, {}, "malformed-payment", TRACE)
    assert (failure.value.status_code, failure.value.code) == (
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "invalid_input",
    )
    assert bank.list_ledger(db) == []
