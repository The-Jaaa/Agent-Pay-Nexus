import json
import os
from decimal import Decimal
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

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
    MerchantSettlement,
    Mandate,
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


def seed(db: Session) -> None:
    existing_ids = set(db.scalars(select(Product.id)))
    original = [
        Product(id="product-sony", merchant_id="merchant-demo", name="Sony WH-CH720N", description="Wireless noise-cancelling headphones", price=Decimal("128.00"), stock=12, category="headphones", image_url=None),
        Product(id="product-jbl", merchant_id="merchant-demo", name="JBL Tune 770NC", description="Adaptive noise-cancelling headphones", price=Decimal("99.00"), stock=8, category="headphones", image_url=None),
        Product(id="product-keyboard", merchant_id="merchant-demo", name="Keychron K2", description="Compact wireless mechanical keyboard", price=Decimal("89.00"), stock=5, category="keyboards", image_url=None),
    ]
    db.add_all([product for product in original if product.id not in existing_ids])
    if (os.getenv("AGENTPAY_CATALOGUE", "").strip() or "full").lower() == "full":
        rows = json.loads((Path(__file__).parent / "data/catalogue.json").read_text(encoding="utf-8"))
        db.add_all([
            Product(id=row["id"], merchant_id="merchant-demo", name=row["name"],
                    description=row["description"], category=row["category"], price=Decimal(row["price"]),
                    stock=row["stock"], image_url=row["image_url"])
            for row in rows if row["id"] not in existing_ids
        ])
    if not db.get(Account, "account-demo"):
        db.add(Account(id="account-demo", owner_id="shopper-demo", masked_number="•••• 4242", balance=Decimal("500.00"), payment_limit=Decimal("250.00")))
    if not db.get(MockCredential, "credential-demo"):
        db.add(MockCredential(id="credential-demo", owner_id="shopper-demo", label="Demo approval credential", masked_value="credential •••• 7A2F"))
    db.flush()


def clear_all_component_data(db: Session) -> None:
    for model in [
        MerchantSettlement, WalletReview, BankAuthorization, CheckoutSnapshot,
        Receipt, LedgerEntry, PaymentTransaction, Signature, Mandate, ApprovalRequest,
        Order, Checkout, CartItem, Cart, SessionProgress, ShoppingRequest, ShoppingSession,
        AuditEvent, MockCredential, Account, Product,
    ]:
        db.execute(delete(model))
