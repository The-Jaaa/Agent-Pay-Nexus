from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator


Identifier = Annotated[str, StringConstraints(min_length=1, max_length=40)]
Money = Annotated[str, StringConstraints(pattern=r"^(?:0|[1-9][0-9]{0,9})\.[0-9]{2}$")]
Currency = Literal["USD"]
Hash = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
Outcome = Literal["approved", "declined", "rejected"]


def utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def timestamp(value: datetime) -> str:
    return utc(value).isoformat().replace("+00:00", "Z")


def money(value: Decimal) -> str:
    return f"{value:.2f}"


class CartSelection(BaseModel):
    product_id: Identifier
    quantity: int = Field(strict=True, ge=1, le=10)


class CheckoutCreation(BaseModel):
    cart_id: Identifier


class CheckoutClaims(BaseModel):
    checkout_id: Identifier
    merchant_id: Identifier
    total: Money
    currency: Currency
    expires_at: str

    @model_validator(mode="after")
    def validate_expiry(self):
        if datetime.fromisoformat(self.expires_at).tzinfo is None:
            raise ValueError("expires_at must include a UTC offset")
        return self


class CheckoutContent(BaseModel):
    checkout_id: Identifier
    checkout_hash: Hash
    total: Money
    currency: Currency


class PaymentContent(BaseModel):
    checkout_id: Identifier
    checkout_hash: Hash
    merchant_id: Identifier
    amount: Money
    currency: Currency


class MandateContents(BaseModel):
    checkout: CheckoutContent
    payment: PaymentContent


class ReviewCreation(BaseModel):
    checkout_id: Identifier
    checkout_jwt: str = Field(max_length=4096)
    session_id: Identifier
    mandate_content: MandateContents


class CheckoutPayload(CheckoutContent):
    decision: Literal["approved"]
    expires_at: str


class PaymentPayload(PaymentContent):
    checkout_mandate_id: Identifier
    account_id: Identifier
    expires_at: str


class SignedEnvelope(BaseModel):
    id: Identifier
    payload_hash: Hash
    signature: str = Field(max_length=256)
    key_id: str = Field(min_length=1, max_length=120)
    signer_role: str = Field(min_length=1, max_length=80)


class SignedCheckout(SignedEnvelope):
    type: Literal["CheckoutMandate"]
    payload: CheckoutPayload


class SignedPayment(SignedEnvelope):
    type: Literal["PaymentMandate"]
    payload: PaymentPayload


class CheckoutVerification(BaseModel):
    checkout_id: Identifier
    checkout_mandate: SignedCheckout


class WalletDecision(BaseModel):
    checkout_id: Identifier
    decision: Literal["approved", "rejected", "pending"]
    checkout_mandate: SignedCheckout | None = None

    @model_validator(mode="after")
    def validate_mandate(self):
        if (self.decision == "approved") != (self.checkout_mandate is not None):
            raise ValueError("Only an approved decision requires a CheckoutMandate")
        return self


class BankRequest(BaseModel):
    payment_mandate: SignedPayment
    account_id: Identifier
    idempotency_key: str = Field(min_length=8, max_length=120)


class PaymentResult(BaseModel):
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
        if self.outcome == "approved":
            if not self.receipt_reference or self.reason is not None:
                raise ValueError("An approved result requires a receipt and no failure reason")
        elif not self.reason or self.receipt_reference is not None:
            raise ValueError("An unsuccessful result requires a reason and no receipt")
        return self
