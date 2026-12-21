"""SQLAlchemy models for the shared AgentPay data and workflow state."""

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .constants import (
    DEFAULT_CURRENCY,
    DEFAULT_DAILY_LIMIT,
    MAX_IDEMPOTENCY_KEY_LENGTH,
    MAX_IDENTIFIER_LENGTH,
    MONEY_DECIMAL_PLACES,
    MONEY_MAX_DIGITS,
    AccountStatus,
    CheckoutStatus,
    OrderStatus,
    ReviewStatus,
    SessionStatus,
)
from .database import Base


def now_utc() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class ShoppingSession(Base):
    """Persist a shopping session's trace, budget, currency, and workflow state."""

    __tablename__ = "shopping_sessions"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    shopper_id: Mapped[str] = mapped_column(String(80), index=True)
    trace_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default=SessionStatus.SEARCHING.value)
    budget: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class ShoppingRequest(Base):
    """Store the shopper's original query and constraints for a session."""

    __tablename__ = "shopping_requests"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("shopping_sessions.id", ondelete="CASCADE"), index=True
    )
    query: Mapped[str] = mapped_column(Text)
    constraints_json: Mapped[str] = mapped_column(Text, default="{}")


class SessionProgress(Base):
    """Record a timestamped step in the Shopping Agent's workflow."""

    __tablename__ = "session_progress"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("shopping_sessions.id", ondelete="CASCADE"), index=True
    )
    step: Mapped[str] = mapped_column(String(80))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class Product(Base):
    """Store catalogue descriptions, prices, stock, and display metadata."""

    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("stock >= 0", name="ck_products_stock_nonnegative"),
        CheckConstraint("price > 0", name="ck_products_price_positive"),
    )
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    merchant_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    name: Mapped[str] = mapped_column(String(160), index=True)
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(60), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(200), nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
    stock: Mapped[int] = mapped_column(default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Cart(Base):
    """Represent the current cart for a shopping session and its line items."""

    __tablename__ = "carts"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("shopping_sessions.id"), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default="active")
    total: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES), default=0)
    items: Mapped[list["CartItem"]] = relationship(cascade="all, delete-orphan")


class CartItem(Base):
    """Store a selected product, quantity, and agreed unit price."""

    __tablename__ = "cart_items"
    __table_args__ = (CheckConstraint("unit_price > 0", name="ck_cart_items_unit_price_positive"),)
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    cart_id: Mapped[str] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"), index=True)
    quantity: Mapped[int] = mapped_column(default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))


class Checkout(Base):
    """Persist a legacy signed checkout and its approval state."""

    __tablename__ = "checkouts"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    cart_id: Mapped[str] = mapped_column(ForeignKey("carts.id"), unique=True)
    merchant_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    total: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
    status: Mapped[str] = mapped_column(String(32), default=CheckoutStatus.PENDING_APPROVAL.value)
    checkout_hash: Mapped[str] = mapped_column(String(64), unique=True)
    checkout_jwt: Mapped[str] = mapped_column(Text)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class Order(Base):
    """Record a completed legacy order and its payment transaction."""

    __tablename__ = "orders"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(ForeignKey("checkouts.id"), unique=True, index=True)
    payment_transaction_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    status: Mapped[str] = mapped_column(String(32), default=OrderStatus.COMPLETED.value)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class ApprovalRequest(Base):
    """Track the shopper's decision for a legacy checkout."""

    __tablename__ = "approval_requests"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(ForeignKey("checkouts.id"), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default=ReviewStatus.PENDING.value)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Mandate(Base):
    """Store a legacy AP2 mandate and its signed payload metadata."""

    __tablename__ = "mandates"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    mandate_type: Mapped[str] = mapped_column(String(32), index=True)
    checkout_id: Mapped[str] = mapped_column(ForeignKey("checkouts.id"), index=True)
    status: Mapped[str] = mapped_column(String(32), default="prepared")
    payload_json: Mapped[str] = mapped_column(Text)
    payload_hash: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class Signature(Base):
    """Store the signature and signer metadata for a legacy mandate."""

    __tablename__ = "signatures"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    mandate_id: Mapped[str] = mapped_column(ForeignKey("mandates.id", ondelete="CASCADE"), index=True)
    signer_role: Mapped[str] = mapped_column(String(80))
    key_id: Mapped[str] = mapped_column(String(120))
    value: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class MockCredential(Base):
    """Represent the shopper's mock Wallet approval credential."""

    __tablename__ = "mock_credentials"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(80), index=True)
    label: Mapped[str] = mapped_column(String(100))
    masked_value: Mapped[str] = mapped_column(String(40))
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Account(Base):
    """Store the mock Bank account balance, limits, and account state."""

    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint("balance >= 0", name="ck_accounts_balance_nonnegative"),
        CheckConstraint("payment_limit > 0", name="ck_accounts_payment_limit_positive"),
        CheckConstraint("daily_limit > 0", name="ck_accounts_daily_limit_positive"),
    )
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(80), index=True)
    masked_number: Mapped[str] = mapped_column(String(40))
    balance: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    payment_limit: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    daily_limit: Mapped[Decimal] = mapped_column(
        Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES), server_default=DEFAULT_DAILY_LIMIT
    )
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
    status: Mapped[str] = mapped_column(String(32), default=AccountStatus.ACTIVE.value)


class PaymentTransaction(Base):
    """Record an idempotent legacy payment authorization and outcome."""

    __tablename__ = "payment_transactions"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_payment_idempotency_key"),)
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(ForeignKey("checkouts.id"), index=True)
    mandate_id: Mapped[str] = mapped_column(ForeignKey("mandates.id"), index=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(MAX_IDEMPOTENCY_KEY_LENGTH))
    request_hash: Mapped[str] = mapped_column(String(64))
    amount: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    status: Mapped[str] = mapped_column(String(32))
    outcome: Mapped[str] = mapped_column(String(32))
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class LedgerEntry(Base):
    """Record a single authorized legacy payment debit and resulting balance."""

    __tablename__ = "ledger_entries"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    transaction_id: Mapped[str] = mapped_column(ForeignKey("payment_transactions.id"), unique=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    entry_type: Mapped[str] = mapped_column(String(16), default="debit")
    balance_after: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class Receipt(Base):
    """Store the one-to-one receipt reference for an authorized legacy payment."""

    __tablename__ = "receipts"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    transaction_id: Mapped[str] = mapped_column(ForeignKey("payment_transactions.id"), unique=True)
    reference: Mapped[str] = mapped_column(String(80), unique=True)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class AuditEvent(Base):
    """Record a correlated and redacted audit event."""

    __tablename__ = "audit_events"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    trace_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    transaction_id: Mapped[str | None] = mapped_column(
        String(MAX_IDENTIFIER_LENGTH), nullable=True, index=True
    )
    component: Mapped[str] = mapped_column(String(60), index=True)
    event_type: Mapped[str] = mapped_column(String(100), index=True)
    outcome: Mapped[str] = mapped_column(String(32), index=True)
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, index=True)


class CheckoutSnapshot(Base):
    """Persist an immutable signed Merchant checkout snapshot and its lifecycle."""

    __tablename__ = "checkout_snapshots"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    cart_id: Mapped[str] = mapped_column(ForeignKey("carts.id"), index=True)
    trace_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    merchant_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    items: Mapped[list] = mapped_column(JSON)
    total: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
    status: Mapped[str] = mapped_column(String(32), default=CheckoutStatus.PENDING_APPROVAL.value)
    checkout_hash: Mapped[str] = mapped_column(String(64), unique=True)
    checkout_jwt: Mapped[str] = mapped_column(Text)
    verified_mandate_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class MerchantSettlement(Base):
    """Record the Merchant's settlement decision for a payment transaction."""

    __tablename__ = "merchant_settlements"
    transaction_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(ForeignKey("checkout_snapshots.id"), index=True)
    evidence_hash: Mapped[str] = mapped_column(String(64))
    order_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    status: Mapped[str] = mapped_column(String(32))
    reason: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class WalletReview(Base):
    """Track the Wallet review, signed mandates, and received payment results."""

    __tablename__ = "wallet_reviews"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    cart_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    session_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    trace_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    checkout_jwt: Mapped[str] = mapped_column(Text)
    checkout_hash: Mapped[str] = mapped_column(String(64))
    mandate_content: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(32), default=ReviewStatus.PENDING.value)
    credential_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    signed_mandates: Mapped[list] = mapped_column(JSON, default=list)
    mandate_verification: Mapped[str | None] = mapped_column(String(32))
    payment_result: Mapped[dict | None] = mapped_column(JSON)
    merchant_result: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)


class BankAuthorization(Base):
    """Persist payment authorization evidence, outcome, and replay identifiers."""

    __tablename__ = "bank_authorizations"
    id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), primary_key=True)
    checkout_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    checkout_hash: Mapped[str] = mapped_column(String(64))
    mandate_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH), index=True)
    approved_checkout_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    approved_mandate_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    trace_id: Mapped[str] = mapped_column(String(MAX_IDENTIFIER_LENGTH))
    idempotency_key: Mapped[str] = mapped_column(String(MAX_IDEMPOTENCY_KEY_LENGTH), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    amount: Mapped[Decimal] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    currency: Mapped[str] = mapped_column(String(3))
    outcome: Mapped[str] = mapped_column(String(32))
    reason: Mapped[str | None] = mapped_column(String(120))
    receipt_reference: Mapped[str | None] = mapped_column(String(80), unique=True)
    ledger_id: Mapped[str | None] = mapped_column(String(MAX_IDENTIFIER_LENGTH), unique=True)
    balance_after: Mapped[Decimal | None] = mapped_column(Numeric(MONEY_MAX_DIGITS, MONEY_DECIMAL_PLACES))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, index=True)
