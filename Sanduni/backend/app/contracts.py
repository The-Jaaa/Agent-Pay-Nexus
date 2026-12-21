"""Validate the shared HTTP contract and canonical money and timestamp formats."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator

from .constants import (
    MAX_IDEMPOTENCY_KEY_LENGTH,
    MAX_IDENTIFIER_LENGTH,
    MAX_QUANTITY,
    MIN_IDEMPOTENCY_KEY_LENGTH,
    MONEY_DECIMAL_PLACES,
    AuthorizationStatus,
    ReviewStatus,
)

Identifier = Annotated[str, StringConstraints(min_length=1, max_length=MAX_IDENTIFIER_LENGTH)]
# Keep literal annotations as the original wire contract, including validation messages.
Money = Annotated[str, StringConstraints(pattern=r"^(?:0|[1-9][0-9]{0,9})\.[0-9]{2}$")]
Currency = Literal["USD"]
Hash = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
Outcome = Literal["approved", "declined", "rejected"]


def utc(value: datetime) -> datetime:
    """Convert an aware timestamp to UTC, treating a naive timestamp as UTC."""
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def timestamp(value: datetime) -> str:
    """Format a timestamp as an ISO 8601 UTC string with a trailing Z."""
    return utc(value).isoformat().replace("+00:00", "Z")


def money(value: Decimal) -> str:
    """Format a decimal amount using the contract's fixed decimal precision."""
    return f"{value:.{MONEY_DECIMAL_PLACES}f}"


class CartSelection(BaseModel):
    """Validate a product identifier and a strict integer quantity."""

    product_id: Identifier
    quantity: int = Field(strict=True, ge=1, le=MAX_QUANTITY)


class CheckoutCreation(BaseModel):
    """Identify the cart to bind to an immutable checkout."""

    cart_id: Identifier


class CheckoutClaims(BaseModel):
    """Validate the signed Merchant checkout claims and expiry."""

    checkout_id: Identifier
    merchant_id: Identifier
    total: Money
    currency: Currency
    expires_at: str

    @model_validator(mode="after")
    def validate_expiry(self):
        """Return the claims or raise ValueError if the expiry lacks a UTC offset."""
        if datetime.fromisoformat(self.expires_at).tzinfo is None:
            raise ValueError("expires_at must include a UTC offset")
        return self


class CheckoutContent(BaseModel):
    """Bind checkout mandate evidence to the checkout hash and total."""

    checkout_id: Identifier
    checkout_hash: Hash
    total: Money
    currency: Currency


class PaymentContent(BaseModel):
    """Bind payment mandate evidence to the checkout, payee, and amount."""

    checkout_id: Identifier
    checkout_hash: Hash
    merchant_id: Identifier
    amount: Money
    currency: Currency


class MandateContents(BaseModel):
    """Pair the checkout and payment content presented for approval."""

    checkout: CheckoutContent
    payment: PaymentContent


class ReviewCreation(BaseModel):
    """Describe the checkout, signed JWT, session, and proposed mandate content."""

    checkout_id: Identifier
    checkout_jwt: str = Field(max_length=4096)
    session_id: Identifier
    mandate_content: MandateContents


class CheckoutPayload(CheckoutContent):
    """Add the approved decision and expiry to the checkout mandate content."""

    decision: Literal["approved"]
    expires_at: str


class PaymentPayload(PaymentContent):
    """Bind the payment content to the checkout mandate, account, and expiry."""

    checkout_mandate_id: Identifier
    account_id: Identifier
    expires_at: str


class SignedEnvelope(BaseModel):
    """Validate the signature, signer metadata, and payload hash of a mandate."""

    id: Identifier
    payload_hash: Hash
    signature: str = Field(max_length=256)
    key_id: str = Field(min_length=1, max_length=120)
    signer_role: str = Field(min_length=1, max_length=80)


class SignedCheckout(SignedEnvelope):
    """Represent a signed CheckoutMandate with its checkout payload."""

    type: Literal["CheckoutMandate"]
    payload: CheckoutPayload


class SignedPayment(SignedEnvelope):
    """Represent a signed PaymentMandate with its payment payload."""

    type: Literal["PaymentMandate"]
    payload: PaymentPayload


class CheckoutVerification(BaseModel):
    """Bind a signed checkout mandate to the checkout being verified."""

    checkout_id: Identifier
    checkout_mandate: SignedCheckout


class WalletDecision(BaseModel):
    """Represent a Wallet decision with evidence when approval is granted."""

    checkout_id: Identifier
    decision: Literal["approved", "rejected", "pending"]
    checkout_mandate: SignedCheckout | None = None

    @model_validator(mode="after")
    def validate_mandate(self):
        """Return a consistent decision or raise ValueError for mismatched evidence."""
        if (self.decision == ReviewStatus.APPROVED) != (self.checkout_mandate is not None):
            raise ValueError("Only an approved decision requires a CheckoutMandate")
        return self


class BankRequest(BaseModel):
    """Represent a signed payment, target account, and idempotency key."""

    payment_mandate: SignedPayment
    account_id: Identifier
    idempotency_key: str = Field(min_length=MIN_IDEMPOTENCY_KEY_LENGTH, max_length=MAX_IDEMPOTENCY_KEY_LENGTH)


class PaymentResult(BaseModel):
    """Bind the Bank outcome and receipt or refusal reason to a checkout."""

    transaction_id: Identifier
    checkout_id: Identifier
    checkout_hash: Hash
    amount: Money
    currency: Currency
    outcome: Outcome
    reason: str | None = Field(default=None, max_length=120)
    receipt_reference: str | None = Field(default=None, max_length=80)

    @model_validator(mode="after")
    def validate_outcome(self):
        """Return a valid payment result or raise ValueError for inconsistent evidence."""
        if self.outcome == AuthorizationStatus.APPROVED:
            if not self.receipt_reference or self.reason is not None:
                raise ValueError("An approved result requires a receipt and no failure reason")
        elif not self.reason or self.receipt_reference is not None:
            raise ValueError("An unsuccessful result requires a reason and no receipt")
        return self
