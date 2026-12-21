"""Request schemas for the legacy-compatible AgentPay HTTP endpoints."""

from decimal import Decimal

from pydantic import BaseModel, Field

from .constants import (
    MAX_IDEMPOTENCY_KEY_LENGTH,
    MAX_IDENTIFIER_LENGTH,
    MAX_QUANTITY,
    MIN_IDEMPOTENCY_KEY_LENGTH,
    MONEY_DECIMAL_PLACES,
    MONEY_MAX_DIGITS,
)


class SessionCreate(BaseModel):
    """Validate a shopper's query, positive budget, and optional search constraints."""

    shopper_id: str = Field(default="shopper-demo", min_length=1, max_length=80)
    query: str = Field(min_length=3, max_length=500)
    budget: Decimal = Field(gt=0, max_digits=MONEY_MAX_DIGITS, decimal_places=MONEY_DECIMAL_PLACES)
    constraints: dict = {}


class CartCreate(BaseModel):
    """Validate a product selection and its requested quantity."""

    session_id: str
    product_id: str
    quantity: int = Field(default=1, ge=1, le=MAX_QUANTITY)


class ApprovalDecision(BaseModel):
    """Identify the mock credential used to approve a checkout."""

    credential_id: str = "credential-demo"


class RejectionDecision(BaseModel):
    """Provide the shopper's reason for rejecting a checkout."""

    reason: str = Field(default="User rejected the exact purchase terms", max_length=300)


class PaymentAuthorization(BaseModel):
    """Identify the mandate, Bank account, and idempotency key for a payment."""

    payment_mandate_id: str
    account_id: str = "account-demo"
    idempotency_key: str = Field(min_length=MIN_IDEMPOTENCY_KEY_LENGTH, max_length=MAX_IDEMPOTENCY_KEY_LENGTH)


class OrderCompletion(BaseModel):
    """Identify the authorized transaction to complete as an order."""

    transaction_id: str


class AuditSubmission(BaseModel):
    """Validate a correlated audit event and its optional details."""

    trace_id: str = Field(min_length=1, max_length=MAX_IDENTIFIER_LENGTH)
    transaction_id: str | None = Field(default=None, max_length=MAX_IDENTIFIER_LENGTH)
    component: str = Field(max_length=60)
    event_type: str = Field(max_length=100)
    outcome: str = Field(max_length=32)
    details: dict = {}
