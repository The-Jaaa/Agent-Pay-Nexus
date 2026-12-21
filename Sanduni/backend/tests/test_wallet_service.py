"""Exercise Secure Wallet rules directly against a disposable SQLite database."""

from copy import deepcopy
from datetime import timedelta
from decimal import Decimal
from http import HTTPStatus

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.common import uid
from app.constants import DEFAULT_CURRENCY, ReviewStatus, SessionStatus
from app.contracts import SignedCheckout, SignedPayment, timestamp
from app.demo_data import seed
from app.models import AuditEvent, Base, WalletReview, now_utc
from app.security import create_checkout_jwt, digest, verify_envelope
from app.services import shopping_service as shopping
from app.services import wallet_service as wallet

CHECKOUT_ID = "wallet-service-checkout"
CART_ID = "wallet-service-cart"
ACCOUNT_ID = "account-demo"
SHOPPER_ID = "shopper-demo"
CREDENTIAL_ID = "credential-demo"
MERCHANT_ID = "merchant-demo"
BUDGET = Decimal("150.00")


@pytest.fixture
def db(monkeypatch):
    """Seed an isolated SQLite session with a shopper credential."""
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            seed(session)
            yield session
    finally:
        engine.dispose()


def checkout_input(*, expires_in=timedelta(minutes=5), total="128.00"):
    """Build signed fixture claims and the matching terms the Wallet receives."""
    claims = {
        "checkout_id": CHECKOUT_ID,
        "merchant_id": MERCHANT_ID,
        "currency": DEFAULT_CURRENCY,
        "total": total,
        "expires_at": timestamp(now_utc() + expires_in),
    }
    evidence = {
        "checkout_id": CHECKOUT_ID,
        "checkout_hash": digest(claims),
        "currency": DEFAULT_CURRENCY,
    }
    content = {
        "checkout": {**evidence, "total": total},
        "payment": {**evidence, "merchant_id": MERCHANT_ID, "amount": total},
    }
    return claims, create_checkout_jwt(claims), content


@pytest.fixture
def shopping_session(db):
    """Create a session with a saved request and its current checkout handoff."""
    query = "Find headphones"
    constraints = {}
    understanding = {
        **shopping.interpret(query, BUDGET, constraints),
        "interpreted_by": shopping.RULES_SOURCE,
    }
    session_id = uid("session")
    shopping.create_session(
        db, session_id, uid("trace"), SHOPPER_ID, query, BUDGET, constraints, understanding
    )
    session = shopping.get_session(db, session_id)
    shopping.record_handoff(db, session, CHECKOUT_ID)
    return session


def save_review(db, shopping_session, checkout_jwt, content, checkout_id=CHECKOUT_ID):
    """Call the service with the same plain values that the router supplies."""
    return wallet.create_review(
        db,
        checkout_id,
        checkout_jwt,
        shopping_session.id,
        content,
        shopping_session.trace_id,
        CART_ID,
    )


@pytest.fixture
def review(db, shopping_session):
    """Save a review with valid, unexpired signed terms."""
    _, checkout_jwt, content = checkout_input()
    return save_review(db, shopping_session, checkout_jwt, content)[0]


def test_review_accepts_verified_unexpired_bound_terms_and_replays(db, shopping_session):
    claims, checkout_jwt, content = checkout_input()
    review, created = save_review(db, shopping_session, checkout_jwt, content)
    replay, created_again = save_review(db, shopping_session, checkout_jwt, content)

    assert created and not created_again
    assert replay.id == review.id
    assert review.status == ReviewStatus.PENDING
    assert review.checkout_hash == digest(claims)
    assert review.mandate_content == content


@pytest.mark.parametrize(
    ("invalid_check", "status", "code"),
    [
        ("signature", HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_checkout_jwt"),
        ("checkout_identity", HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_checkout_jwt"),
        ("expiry", HTTPStatus.CONFLICT, "checkout_expired"),
        ("checkout_terms", HTTPStatus.UNPROCESSABLE_ENTITY, "review_binding_mismatch"),
        ("payment_terms", HTTPStatus.UNPROCESSABLE_ENTITY, "review_binding_mismatch"),
    ],
)
def test_review_rejects_invalid_evidence(db, shopping_session, invalid_check, status, code):
    expires_in = timedelta(seconds=-1) if invalid_check == "expiry" else timedelta(minutes=5)
    _, checkout_jwt, content = checkout_input(expires_in=expires_in)
    checkout_id = CHECKOUT_ID
    if invalid_check == "signature":
        header, payload, signature = checkout_jwt.split(".")
        different_prefix = "A" if signature.startswith("B") else "B"
        checkout_jwt = f"{header}.{payload}.{different_prefix}{signature[1:]}"
    elif invalid_check == "checkout_identity":
        checkout_id = "different-checkout"
    elif invalid_check == "checkout_terms":
        content["checkout"]["total"] = "129.00"
    elif invalid_check == "payment_terms":
        content["payment"]["amount"] = "129.00"

    with pytest.raises(wallet.WalletError) as rejected:
        save_review(db, shopping_session, checkout_jwt, content, checkout_id)

    assert rejected.value.status_code == status
    assert rejected.value.code == code
    assert db.scalar(select(func.count()).select_from(WalletReview)) == 0


def test_mandates_verify_and_signatures_change_with_terms(monkeypatch):
    claims, _, content = checkout_input()
    # Fix the generated IDs so changed signature bytes can be attributed to changed terms.
    monkeypatch.setattr(wallet, "uid", lambda prefix: f"{prefix}_fixture")
    checkout, payment = wallet.issue_review_mandates(content, ACCOUNT_ID, claims["expires_at"])
    assert verify_envelope(SignedCheckout.model_validate(checkout))
    assert verify_envelope(SignedPayment.model_validate(payment))
    assert payment["payload"]["checkout_mandate_id"] == checkout["id"]

    changed_content = deepcopy(content)
    changed_content["checkout"]["total"] = "129.00"
    changed_content["payment"]["amount"] = "129.00"
    changed_checkout, changed_payment = wallet.issue_review_mandates(
        changed_content, ACCOUNT_ID, claims["expires_at"]
    )
    assert verify_envelope(SignedCheckout.model_validate(changed_checkout))
    assert verify_envelope(SignedPayment.model_validate(changed_payment))
    assert changed_checkout["signature"] != checkout["signature"]
    assert changed_payment["signature"] != payment["signature"]

    changed_checkout["signature"] = checkout["signature"]
    changed_payment["signature"] = payment["signature"]
    assert not verify_envelope(SignedCheckout.model_validate(changed_checkout))
    assert not verify_envelope(SignedPayment.model_validate(changed_payment))


@pytest.fixture
def withdrawn_checkouts(monkeypatch):
    """Record Merchant withdrawals without depending on a Merchant route or real checkout."""
    withdrawals = []

    def withdraw(_db, checkout_id, trace, reason):
        withdrawals.append((checkout_id, trace, reason))
        return True

    monkeypatch.setattr(wallet, "withdraw_checkout", withdraw)
    return withdrawals


def test_reject_is_idempotent(db, review, shopping_session, withdrawn_checkouts):
    first = wallet.reject_review(db, review, shopping_session, "First decision")
    second = wallet.reject_review(db, review, shopping_session, "Repeated request")

    assert first == second == {"checkout_id": CHECKOUT_ID, "status": ReviewStatus.REJECTED.value}
    assert withdrawn_checkouts == [(CHECKOUT_ID, review.trace_id, "First decision")]
    assert review.signed_mandates == []
    assert shopping_session.status == SessionStatus.CHECKOUT_REJECTED
    rejection_events = db.scalars(
        select(AuditEvent).where(
            AuditEvent.trace_id == review.trace_id, AuditEvent.event_type == "checkout.rejected"
        )
    ).all()
    assert len(rejection_events) == 1


def test_approve_after_reject_returns_decision_conflict(db, review, shopping_session, withdrawn_checkouts):
    wallet.reject_review(db, review, shopping_session, "Shopper declined")

    with pytest.raises(wallet.WalletError) as rejected:
        wallet.approve_review(db, review, shopping_session, CREDENTIAL_ID)

    assert rejected.value.status_code == HTTPStatus.CONFLICT
    assert rejected.value.code == "decision_conflict"
    assert review.status == ReviewStatus.REJECTED
    assert review.signed_mandates == []


def test_approval_does_not_sign_changed_terms(db, review, shopping_session, monkeypatch):
    monkeypatch.setattr(wallet, "review_terms_current", lambda *_args: False)

    with pytest.raises(wallet.WalletError) as rejected:
        wallet.approve_review(db, review, shopping_session, CREDENTIAL_ID)

    assert rejected.value.status_code == HTTPStatus.CONFLICT
    assert rejected.value.code == "checkout_terms_changed"
    assert review.status == ReviewStatus.REJECTED
    assert shopping_session.status == SessionStatus.CHECKOUT_REJECTED
    assert review.signed_mandates == []
