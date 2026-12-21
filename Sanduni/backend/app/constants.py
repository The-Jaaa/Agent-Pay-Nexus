"""Shared identifiers, workflow states, and validation limits for AgentPay."""

from enum import StrEnum


class SessionStatus(StrEnum):
    """Stored Shopping Agent session states."""

    SEARCHING = "searching"
    CLARIFICATION_REQUIRED = "clarification_required"
    OFFERS_READY = "offers_ready"
    CART_READY = "cart_ready"
    AWAITING_WALLET_APPROVAL = "awaiting_wallet_approval"
    APPROVED_FOR_PAYMENT = "approved_for_payment"
    CHECKOUT_REJECTED = "checkout_rejected"
    PAYMENT_REJECTED = "payment_rejected"
    COMPLETED = "completed"


class CheckoutStatus(StrEnum):
    """States of legacy checkouts and Merchant checkout snapshots."""

    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"
    SUPERSEDED = "superseded"
    PAYMENT_REJECTED = "payment_rejected"
    COMPLETED = "completed"


class OrderStatus(StrEnum):
    """Order and Merchant settlement outcomes."""

    COMPLETED = "completed"
    REJECTED = "rejected"


class ReviewStatus(StrEnum):
    """Wallet review and legacy approval request states."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class AccountStatus(StrEnum):
    """Account state explicitly defined by the current demo."""

    ACTIVE = "active"


class AuthorizationStatus(StrEnum):
    """Outcomes reported by Mock Bank payment authorization."""

    APPROVED = "approved"
    DECLINED = "declined"
    REJECTED = "rejected"


class MandateType(StrEnum):
    """AP2 mandate types supported by the existing contracts."""

    CHECKOUT = "CheckoutMandate"
    PAYMENT = "PaymentMandate"


DEFAULT_CURRENCY = "USD"
DEFAULT_DAILY_LIMIT = "500.00"
MAX_QUANTITY = 10
MAX_IDENTIFIER_LENGTH = 40
MONEY_MAX_DIGITS = 12
MONEY_DECIMAL_PLACES = 2
MIN_IDEMPOTENCY_KEY_LENGTH = 8
MAX_IDEMPOTENCY_KEY_LENGTH = 120
