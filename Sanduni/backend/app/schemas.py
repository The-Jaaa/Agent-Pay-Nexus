from decimal import Decimal

from pydantic import BaseModel, Field


class SessionCreate(BaseModel):
    shopper_id: str = Field(default="shopper-demo", min_length=1, max_length=80)
    query: str = Field(min_length=3, max_length=500)
    budget: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    constraints: dict = {}


class CartCreate(BaseModel):
    session_id: str
    product_id: str
    quantity: int = Field(default=1, ge=1, le=10)


class ApprovalDecision(BaseModel):
    credential_id: str = "credential-demo"


class RejectionDecision(BaseModel):
    reason: str = Field(default="User rejected the exact purchase terms", max_length=300)


class PaymentAuthorization(BaseModel):
    payment_mandate_id: str
    account_id: str = "account-demo"
    idempotency_key: str = Field(min_length=8, max_length=120)


class OrderCompletion(BaseModel):
    transaction_id: str


class AuditSubmission(BaseModel):
    trace_id: str = Field(min_length=1, max_length=40)
    transaction_id: str | None = Field(default=None, max_length=40)
    component: str = Field(max_length=60)
    event_type: str = Field(max_length=100)
    outcome: str = Field(max_length=32)
    details: dict = {}
