"""Seed and clear the shared demo fixtures and define the Audit scenario presets."""

import json
import os
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .constants import DEFAULT_DAILY_LIMIT
from .models import (
    Account,
    ApprovalRequest,
    AuditEvent,
    BankAuthorization,
    Cart,
    CartItem,
    Checkout,
    CheckoutSnapshot,
    LedgerEntry,
    Mandate,
    MerchantSettlement,
    MockCredential,
    Order,
    PaymentTransaction,
    Product,
    Receipt,
    SessionProgress,
    ShoppingRequest,
    ShoppingSession,
    Signature,
    WalletReview,
)

DEFAULT_SCENARIO = "A"
DEMO_ACCOUNT_ID = "account-demo"
DEMO_SHOPPER_ID = "shopper-demo"
DEMO_CREDENTIAL_ID = "credential-demo"
DEMO_MERCHANT_ID = "merchant-demo"
DEMO_PRODUCT_ID = "product-sony"
DEMO_BALANCE = Decimal("500.00")
DEMO_PAYMENT_LIMIT = Decimal("250.00")
DEMO_DAILY_LIMIT = Decimal(DEFAULT_DAILY_LIMIT)
DEMO_STOCK = 12
FULL_CATALOGUE = "full"
CATALOGUE_PATH = Path(__file__).parent / "data" / "catalogue.json"

BASE_CATALOGUE = (
    {
        "id": DEMO_PRODUCT_ID,
        "name": "Sony WH-CH720N",
        "description": "Wireless noise-cancelling headphones",
        "price": Decimal("128.00"),
        "stock": DEMO_STOCK,
        "category": "headphones",
    },
    {
        "id": "product-jbl",
        "name": "JBL Tune 770NC",
        "description": "Adaptive noise-cancelling headphones",
        "price": Decimal("99.00"),
        "stock": 8,
        "category": "headphones",
    },
    {
        "id": "product-keyboard",
        "name": "Keychron K2",
        "description": "Compact wireless mechanical keyboard",
        "price": Decimal("89.00"),
        "stock": 5,
        "category": "keyboards",
    },
)


@dataclass(frozen=True)
class Scenario:
    """Describe the label, bank limits, and Sony stock applied by a demo preset."""

    label: str
    balance: Decimal = DEMO_BALANCE
    payment_limit: Decimal = DEMO_PAYMENT_LIMIT
    daily_limit: Decimal = DEMO_DAILY_LIMIT
    stock: int = DEMO_STOCK


# A completes a normal purchase; B and C exercise distinct bank rejection reasons.
# D removes the Sony offer; E and F use the happy-path data to exercise idempotency.
# G makes the daily cap fail while the per-payment cap and balance permit the debit.
SCENARIOS = {
    DEFAULT_SCENARIO: Scenario("Happy path"),
    "B": Scenario("Insufficient funds", balance=Decimal("40.00")),
    "C": Scenario("Payment limit exceeded", payment_limit=Decimal("50.00")),
    "D": Scenario("Out of stock", stock=0),
    "E": Scenario("Idempotency replay"),
    "F": Scenario("Conflicting idempotency request"),
    "G": Scenario("Daily limit exceeded", daily_limit=Decimal("100.00")),
}


def seed(db: Session) -> None:
    """Flush missing fixtures to the supplied session, preserving fixtures that already exist."""
    existing_ids = set(db.scalars(select(Product.id)))
    db.add_all(
        Product(**product, merchant_id=DEMO_MERCHANT_ID, image_url=None)
        for product in BASE_CATALOGUE
        if product["id"] not in existing_ids
    )
    if (os.getenv("AGENTPAY_CATALOGUE", "").strip() or FULL_CATALOGUE).lower() == FULL_CATALOGUE:
        rows = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
        db.add_all(
            Product(
                id=row["id"],
                merchant_id=DEMO_MERCHANT_ID,
                name=row["name"],
                description=row["description"],
                category=row["category"],
                price=Decimal(row["price"]),
                stock=row["stock"],
                image_url=row["image_url"],
            )
            for row in rows
            if row["id"] not in existing_ids
        )
    if not db.get(Account, DEMO_ACCOUNT_ID):
        db.add(
            Account(
                id=DEMO_ACCOUNT_ID,
                owner_id=DEMO_SHOPPER_ID,
                masked_number="•••• 4242",
                balance=DEMO_BALANCE,
                payment_limit=DEMO_PAYMENT_LIMIT,
                daily_limit=DEMO_DAILY_LIMIT,
            )
        )
    if not db.get(MockCredential, DEMO_CREDENTIAL_ID):
        db.add(
            MockCredential(
                id=DEMO_CREDENTIAL_ID,
                owner_id=DEMO_SHOPPER_ID,
                label="Demo approval credential",
                masked_value="credential •••• 7A2F",
            )
        )
    db.flush()


def clear_all_component_data(db: Session) -> None:
    """Delete demo rows in foreign-key order within the supplied transaction."""
    for model in (
        MerchantSettlement,
        WalletReview,
        BankAuthorization,
        CheckoutSnapshot,
        Receipt,
        LedgerEntry,
        PaymentTransaction,
        Signature,
        Mandate,
        ApprovalRequest,
        Order,
        Checkout,
        CartItem,
        Cart,
        SessionProgress,
        ShoppingRequest,
        ShoppingSession,
        AuditEvent,
        MockCredential,
        Account,
        Product,
    ):
        db.execute(delete(model))
