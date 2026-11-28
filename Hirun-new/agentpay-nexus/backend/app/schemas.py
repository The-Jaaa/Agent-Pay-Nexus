from decimal import Decimal

from pydantic import BaseModel, Field


class SessionCreate(BaseModel):
    shopper_id: str = "shopper-demo"
    query: str = Field(min_length=3, max_length=500)
    budget: Decimal = Field(gt=0)
    constraints: dict = {}


class SessionRefine(BaseModel):
    """A follow-up message in the same shopping conversation ("cheaper", "only Sony", "under $100")."""
    message: str = Field(min_length=1, max_length=300)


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
    trace_id: str
    transaction_id: str | None = None
    session_id: str | None = None
    actor_id: str | None = None
    component: str
    event_type: str
    outcome: str
    details: dict = {}


class WalletPayment(BaseModel):
    payment_mandate_id: str
    account_id: str = "account-demo"
    idempotency_key: str = Field(min_length=8, max_length=120)
