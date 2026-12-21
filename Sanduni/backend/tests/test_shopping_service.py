"""Exercise Shopping rules without an HTTP client or live services."""

from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.constants import DEFAULT_CURRENCY, MandateType, ReviewStatus, SessionStatus
from app.contracts import CheckoutVerification
from app.demo_data import seed
from app.models import Base
from app.services import shopping_service as shopping


@pytest.fixture
def db(monkeypatch):
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            seed(session)
            yield session
    finally:
        engine.dispose()


def open_session(db, query, budget):
    understanding = {**shopping.interpret(query, budget, {}), "interpreted_by": shopping.RULES_SOURCE}
    result = shopping.create_session(
        db,
        "service-session",
        "service-trace",
        "shopper-demo",
        query,
        budget,
        {},
        understanding,
    )
    return shopping.get_session(db, result["id"])


@pytest.mark.parametrize(
    ("query", "budget", "constraints", "keywords", "max_price", "quantity"),
    [
        ("Find two headphones under USD 200", "250", {}, ["headphones"], "200.00", 2),
        ("Find headphones under $300", "250", {"max_price": "199.999"}, ["headphones"], "199.99", 1),
        (
            "Find keyboards",
            "150",
            {"quantity": 3, "keywords": ["Wireless", "keyboards"]},
            ["keyboards", "wireless"],
            "150.00",
            3,
        ),
    ],
)
def test_parse_budget_quantity_and_category(query, budget, constraints, keywords, max_price, quantity):
    assert shopping.interpret(query, Decimal(budget), constraints) == {
        "keywords": keywords,
        "max_price": max_price,
        "quantity": quantity,
    }


def test_invalid_explicit_budget_is_a_domain_error():
    with pytest.raises(shopping.ShoppingError) as error:
        shopping.interpret("Find headphones", Decimal("150"), {"max_price": "NaN"})
    assert error.value.status_code == 422
    assert error.value.code == "invalid_budget"


@pytest.mark.parametrize(
    ("query", "budget", "product_ids"),
    [
        ("Find headphones", "150", ["product-jbl", "product-sony"]),
        ("Find two headphones", "200", ["product-jbl"]),
        ("Find keyboards", "150", ["product-keyboard"]),
    ],
)
def test_matching_and_ranking_use_category_and_per_unit_cap(db, query, budget, product_ids):
    session = open_session(db, query, Decimal(budget))
    offers = shopping.get_offers(db, session)
    assert [offer["product_id"] for offer in offers] == product_ids
    assert "catalogue_search" in [row["step"] for row in shopping.get_progress(db, session.id)]


def test_denied_gemini_keeps_the_rules_interpretation(monkeypatch):
    def deny(_query, _budget, *, on_failure, on_route):
        on_route("gateway")
        on_failure("gemini_gateway_denied")
        return None

    monkeypatch.setattr(shopping, "gemini_interpret", deny)
    monkeypatch.setattr(shopping, "configured_gemini_keys", tuple)

    assert shopping.understand("Find two headphones under $200", Decimal("250"), {}) == {
        "keywords": ["headphones"],
        "quantity": 2,
        "max_price": "200.00",
        "interpreted_by": "rules",
        "fallback_reason": "gemini_gateway_denied",
        "llm_route": "gateway",
    }


def test_approved_mandate_advances_to_payment(db, monkeypatch):
    session = open_session(db, "Find headphones", Decimal("150"))
    checkout_id = "service-checkout"
    shopping.record_handoff(db, session, checkout_id)
    evidence = {
        "id": "service-mandate",
        "type": MandateType.CHECKOUT.value,
        "payload_hash": "0" * 64,
        "signature": "fixture",
        "key_id": "fixture",
        "signer_role": "wallet",
        "payload": {
            "checkout_id": checkout_id,
            "checkout_hash": "1" * 64,
            "total": "128.00",
            "currency": DEFAULT_CURRENCY,
            "decision": ReviewStatus.APPROVED.value,
            "expires_at": "2030-01-01T00:00:00Z",
        },
    }

    def accept(database, body: CheckoutVerification, trace):
        assert database is db
        assert body.checkout_id == checkout_id
        assert body.checkout_mandate.id == evidence["id"]
        assert trace == session.trace_id
        return {"result": "accepted"}

    monkeypatch.setattr(shopping, "verification", accept)
    assert shopping.handle_mandates(db, session, checkout_id, ReviewStatus.APPROVED.value, evidence) == {
        "accepted": True,
        "result": "accepted",
    }
    assert session.status == SessionStatus.APPROVED_FOR_PAYMENT
    assert "checkout_accepted" in [row["step"] for row in shopping.get_progress(db, session.id)]


def test_rejected_mandate_does_not_call_merchant(db, monkeypatch):
    session = open_session(db, "Find headphones", Decimal("150"))
    checkout_id = "service-checkout"
    shopping.record_handoff(db, session, checkout_id)

    def unexpected(*_args):
        pytest.fail("A declined decision does not need Merchant verification")

    monkeypatch.setattr(shopping, "verification", unexpected)
    assert shopping.handle_mandates(db, session, checkout_id, ReviewStatus.REJECTED.value, None) == {
        "accepted": False,
        "result": "rejected",
    }
    assert session.status == SessionStatus.CHECKOUT_REJECTED
    assert "checkout_rejected" in [row["step"] for row in shopping.get_progress(db, session.id)]
