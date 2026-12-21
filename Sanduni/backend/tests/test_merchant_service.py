"""Exercise Merchant rules directly against a disposable SQLite database."""

from decimal import Decimal
from http import HTTPStatus

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.constants import AuthorizationStatus, CheckoutStatus, MandateType, OrderStatus, ReviewStatus
from app.contracts import money, timestamp
from app.demo_data import seed
from app.models import Base, Cart, CheckoutSnapshot, MerchantSettlement, Product, ShoppingSession
from app.security import signed_mandate
from app.services import merchant_service as merchant

TRACE_ID = "trace_merchant_test"
PRODUCT_ID = "product-sony"
SESSION_ID = "session-merchant-test"
QUANTITY = 2


@pytest.fixture
def db(monkeypatch):
    """Seed the basic demo catalogue and a shopping session in an isolated database."""
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            seed(session)
            session.add(
                ShoppingSession(
                    id=SESSION_ID,
                    trace_id=TRACE_ID,
                    shopper_id="shopper-demo",
                    budget=Decimal("300.00"),
                )
            )
            session.commit()
            yield session
    finally:
        engine.dispose()


@pytest.fixture
def pending_snapshot(db):
    """Create a pending snapshot for two units of the seeded product."""
    cart = merchant.update_cart(db, SESSION_ID, PRODUCT_ID, QUANTITY, TRACE_ID)
    snapshot, _created = merchant.create_snapshot(db, cart["cart_id"], TRACE_ID)
    db.commit()
    return snapshot


def checkout_mandate(snapshot, *, total=None):
    """Sign the fixture checkout terms, optionally using a different total."""
    return signed_mandate(
        "mandate-review",
        MandateType.CHECKOUT.value,
        {
            "checkout_id": snapshot.id,
            "checkout_hash": snapshot.checkout_hash,
            "total": total if total is not None else money(snapshot.total),
            "currency": snapshot.currency,
            "decision": ReviewStatus.APPROVED.value,
            "expires_at": timestamp(snapshot.expires_at),
        },
    )


def approved_payment(snapshot):
    """Build the plain, validated evidence shape passed by the payment adapter."""
    return {
        "transaction_id": "transaction-merchant-test",
        "checkout_id": snapshot.id,
        "checkout_hash": snapshot.checkout_hash,
        "amount": money(snapshot.total),
        "currency": snapshot.currency,
        "outcome": AuthorizationStatus.APPROVED.value,
        "reason": None,
        "receipt_reference": "receipt-merchant-test",
    }


def test_create_snapshot_reuses_pending_terms(db, pending_snapshot):
    """An unchanged pending checkout keeps its original ID and signed evidence."""
    reused, created = merchant.create_snapshot(db, pending_snapshot.cart_id, TRACE_ID)

    assert created is False
    assert reused.id == pending_snapshot.id
    assert db.scalar(select(func.count(CheckoutSnapshot.id))) == 1


def test_create_snapshot_replaces_pending_terms_when_fresh(db, pending_snapshot):
    """A fresh review supersedes the prior snapshot and creates a new pending one."""
    new_snapshot, created = merchant.create_snapshot(db, pending_snapshot.cart_id, TRACE_ID, fresh=True)

    assert created is True
    assert new_snapshot.id != pending_snapshot.id
    assert new_snapshot.status == CheckoutStatus.PENDING_APPROVAL
    assert pending_snapshot.status == CheckoutStatus.SUPERSEDED
    assert db.scalar(select(func.count(CheckoutSnapshot.id))) == 2


def test_verification_accepts_matching_mandate(db, pending_snapshot):
    """Matching signed terms verify the snapshot and bind the mandate ID."""
    mandate = checkout_mandate(pending_snapshot)

    result = merchant.verification(db, pending_snapshot.id, mandate, TRACE_ID)

    assert result == {"result": merchant.MANDATE_ACCEPTED}
    assert pending_snapshot.status == CheckoutStatus.VERIFIED
    assert pending_snapshot.verified_mandate_id == mandate["id"]


def test_verification_rejects_mismatched_terms(db, pending_snapshot):
    """A different total is rejected and leaves the checkout pending."""
    mandate = checkout_mandate(pending_snapshot, total="1.00")

    result = merchant.verification(db, pending_snapshot.id, mandate, TRACE_ID)

    assert result == {"result": merchant.MANDATE_REJECTED, "reason": merchant.INVALID_CHECKOUT_MANDATE}
    assert pending_snapshot.status == CheckoutStatus.PENDING_APPROVAL
    assert pending_snapshot.verified_mandate_id is None


def test_settle_payment_reduces_stock_once(db, pending_snapshot):
    """Replaying approved evidence returns the same order and keeps the first stock deduction."""
    product = db.get(Product, PRODUCT_ID)
    original_stock = product.stock
    merchant.verification(db, pending_snapshot.id, checkout_mandate(pending_snapshot), TRACE_ID)
    evidence = approved_payment(pending_snapshot)

    completed = merchant.settle_payment(db, evidence, TRACE_ID)
    db.commit()
    replayed = merchant.settle_payment(
        db, {field: value for field, value in evidence.items() if field != "reason"}, TRACE_ID
    )
    db.commit()

    assert completed["status"] == OrderStatus.COMPLETED
    assert completed["replayed"] is False
    assert replayed == {**completed, "replayed": True}
    assert product.stock == original_stock - QUANTITY
    assert db.scalar(select(func.count(MerchantSettlement.transaction_id))) == 1


def test_withdraw_transitions_pending_checkout(db, pending_snapshot):
    """The matching shopper may withdraw once while the checkout is pending."""
    assert merchant.withdraw_checkout(db, pending_snapshot.id, TRACE_ID, None) is True
    assert pending_snapshot.status == CheckoutStatus.REJECTED
    assert merchant.withdraw_checkout(db, pending_snapshot.id, TRACE_ID, None) is False


@pytest.mark.parametrize("status", [CheckoutStatus.VERIFIED, CheckoutStatus.COMPLETED])
def test_withdraw_leaves_non_pending_checkout_unchanged(db, pending_snapshot, status):
    """A verified or completed checkout cannot be withdrawn."""
    pending_snapshot.status = status.value
    db.commit()

    assert merchant.withdraw_checkout(db, pending_snapshot.id, TRACE_ID, None) is False
    assert pending_snapshot.status == status


def test_update_cart_rejects_out_of_stock_product(db):
    """Stock shortage rejects a selection before a cart is written."""
    db.get(Product, PRODUCT_ID).stock = 0
    db.flush()

    with pytest.raises(merchant.MerchantError) as error:
        merchant.update_cart(db, SESSION_ID, PRODUCT_ID, QUANTITY, TRACE_ID)

    assert (error.value.status_code, error.value.code) == (HTTPStatus.CONFLICT, merchant.INSUFFICIENT_STOCK)
    assert db.scalar(select(Cart.id)) is None


def test_settlement_rejects_stock_loss_after_verification(db, pending_snapshot):
    """A change in available stock after verification prevents order creation."""
    merchant.verification(db, pending_snapshot.id, checkout_mandate(pending_snapshot), TRACE_ID)
    product = db.get(Product, PRODUCT_ID)
    product.stock = 0
    db.flush()

    result = merchant.settle_payment(db, approved_payment(pending_snapshot), TRACE_ID)

    assert result == {
        "status": OrderStatus.REJECTED,
        "replayed": False,
        "reason": merchant.CHECKOUT_TERMS_CHANGED,
    }
    assert pending_snapshot.status == CheckoutStatus.PAYMENT_REJECTED
    assert product.stock == 0


def test_settlement_rejects_incomplete_payment_evidence(db, pending_snapshot):
    """An incomplete payment result raises a domain error before settlement can write."""
    evidence = approved_payment(pending_snapshot)
    del evidence["receipt_reference"]

    with pytest.raises(merchant.MerchantError) as error:
        merchant.settle_payment(db, evidence, TRACE_ID)

    assert (error.value.status_code, error.value.code) == (
        HTTPStatus.UNPROCESSABLE_ENTITY,
        merchant.INVALID_INPUT,
    )
    assert db.scalar(select(MerchantSettlement.transaction_id)) is None
