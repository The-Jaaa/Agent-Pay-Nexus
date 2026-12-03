import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine, get_db
from .models import (
    Account,
    ApprovalRequest,
    AuditEvent,
    Cart,
    CartItem,
    Checkout,
    LedgerEntry,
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
    now_utc,
)
from .schemas import ApprovalDecision, AuditSubmission, CartCreate, OrderCompletion, PaymentAuthorization, RejectionDecision, SessionCreate
from .security import TRUSTED_SURFACE_KEY_ID, TRUSTED_SURFACE_SIGNING_SECRET, create_checkout_jwt, digest, sign, verify_signature


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="AgentPay Nexus API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "agentpay-demo-admin")


def uid(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def as_float(value) -> float:
    return float(value or 0)


def iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def trace_for_checkout(db: Session, checkout: Checkout) -> str:
    cart = db.get(Cart, checkout.cart_id)
    session = db.get(ShoppingSession, cart.session_id) if cart else None
    return session.trace_id if session else "trace-unknown"


def audit(
    db: Session,
    component: str,
    event_type: str,
    outcome: str,
    trace_id: str,
    details: dict | None = None,
    transaction_id: str | None = None,
) -> None:
    clean = {key: value for key, value in (details or {}).items() if key.lower() not in {"signature", "token", "secret"}}
    db.add(
        AuditEvent(
            id=uid("evt"),
            trace_id=trace_id,
            transaction_id=transaction_id,
            component=component,
            event_type=event_type,
            outcome=outcome,
            details_json=json.dumps(clean, sort_keys=True, default=str),
        )
    )


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Authorized demo administrator required")


def seed(db: Session) -> None:
    if not db.get(Product, "product-sony"):
        db.add_all(
            [
                Product(id="product-sony", merchant_id="merchant-demo", name="Sony WH-CH720N", description="Wireless noise-cancelling headphones", price=Decimal("128.00"), stock=12),
                Product(id="product-jbl", merchant_id="merchant-demo", name="JBL Tune 770NC", description="Adaptive noise-cancelling headphones", price=Decimal("99.00"), stock=8),
                Product(id="product-keyboard", merchant_id="merchant-demo", name="Keychron K2", description="Compact wireless mechanical keyboard", price=Decimal("89.00"), stock=5),
            ]
        )
    if not db.get(Account, "account-demo"):
        db.add(Account(id="account-demo", owner_id="shopper-demo", masked_number="•••• 4242", balance=Decimal("500.00"), payment_limit=Decimal("250.00")))
    if not db.get(MockCredential, "credential-demo"):
        db.add(MockCredential(id="credential-demo", owner_id="shopper-demo", label="Demo approval credential", masked_value="credential •••• 7A2F"))
    db.commit()


def clear_all_component_data(db: Session) -> None:
    for model in [Receipt, LedgerEntry, PaymentTransaction, Signature, Mandate, ApprovalRequest, Order, Checkout, CartItem, Cart, SessionProgress, ShoppingRequest, ShoppingSession, AuditEvent, MockCredential, Account, Product]:
        db.execute(delete(model))
    db.commit()


@app.get("/api")
def api_root():
    return {"name": "AgentPay Nexus", "version": "0.1.0", "mode": "mock-data reference implementation"}


# Jayalath: Conversational Shopping Agent
@app.post("/api/shopping/sessions", status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)):
    session = ShoppingSession(id=uid("session"), shopper_id=body.shopper_id, trace_id=uid("trace"), budget=body.budget, status="offers_ready")
    db.add(session)
    db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=body.query, constraints_json=json.dumps(body.constraints)))
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, step="catalogue_search", message="Merchant catalogue searched using the shopper constraints"))
    audit(db, "shopping-agent", "shopping.session.created", "success", session.trace_id, {"session_id": session.id, "budget": str(body.budget)})
    db.commit()
    return {"id": session.id, "trace_id": session.trace_id, "status": session.status, "budget": as_float(session.budget), "query": body.query}


@app.get("/api/shopping/sessions")
def list_sessions(db: Session = Depends(get_db)):
    rows = db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc())).all()
    return [{"id": row.id, "trace_id": row.trace_id, "status": row.status, "budget": as_float(row.budget), "created_at": iso(row.created_at)} for row in rows]


@app.get("/api/shopping/sessions/{session_id}/progress")
def session_progress(session_id: str, db: Session = Depends(get_db)):
    rows = db.scalars(select(SessionProgress).where(SessionProgress.session_id == session_id).order_by(SessionProgress.created_at)).all()
    return [{"step": row.step, "message": row.message, "created_at": iso(row.created_at)} for row in rows]


@app.get("/api/products")
def list_products(q: str = "", max_price: Decimal | None = None, db: Session = Depends(get_db)):
    stmt = select(Product).where(Product.active.is_(True))
    if q:
        stmt = stmt.where(or_(Product.name.ilike(f"%{q}%"), Product.description.ilike(f"%{q}%")))
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)
    rows = db.scalars(stmt.order_by(Product.price)).all()
    return [{"id": row.id, "name": row.name, "description": row.description, "price": as_float(row.price), "currency": row.currency, "stock": row.stock} for row in rows]


# Dahamsa: Merchant and Cart
@app.post("/api/merchant/carts", status_code=201)
def create_cart(body: CartCreate, db: Session = Depends(get_db)):
    shopping = db.get(ShoppingSession, body.session_id)
    product = db.get(Product, body.product_id)
    if not shopping or not product or not product.active:
        raise HTTPException(status_code=404, detail="Session or product not found")
    if product.stock < body.quantity:
        audit(db, "merchant", "cart.item.rejected", "failure", shopping.trace_id, {"reason": "insufficient_stock", "product_id": body.product_id})
        db.commit()
        raise HTTPException(status_code=409, detail="Insufficient stock")
    total = product.price * body.quantity
    if total > shopping.budget:
        audit(db, "merchant", "cart.item.rejected", "failure", shopping.trace_id, {"reason": "over_budget", "total": str(total)})
        db.commit()
        raise HTTPException(status_code=409, detail="Selected item exceeds the session budget")
    cart = Cart(id=uid("cart"), session_id=shopping.id, total=total)
    db.add(cart)
    db.add(CartItem(id=uid("item"), cart_id=cart.id, product_id=product.id, quantity=body.quantity, unit_price=product.price))
    shopping.status = "cart_ready"
    db.add(SessionProgress(id=uid("progress"), session_id=shopping.id, step="cart_created", message=f"{product.name} added to the merchant cart"))
    audit(db, "merchant", "cart.created", "success", shopping.trace_id, {"cart_id": cart.id, "total": str(total)})
    db.commit()
    return {"id": cart.id, "session_id": cart.session_id, "total": as_float(cart.total), "status": cart.status}


@app.post("/api/merchant/checkouts/{cart_id}", status_code=201)
def create_checkout(cart_id: str, db: Session = Depends(get_db)):
    cart = db.get(Cart, cart_id)
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    existing = db.scalar(select(Checkout).where(Checkout.cart_id == cart_id))
    if existing:
        return checkout_view(db, existing)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id))
    product = db.get(Product, item.product_id) if item else None
    shopping = db.get(ShoppingSession, cart.session_id)
    if not item or not product or product.stock < item.quantity or item.unit_price != product.price:
        audit(db, "merchant", "checkout.creation", "failure", shopping.trace_id, {"reason": "price_or_stock_changed"})
        db.commit()
        raise HTTPException(status_code=409, detail="Price or stock changed; rebuild the cart")
    checkout_id = uid("checkout")
    expires = now_utc() + timedelta(minutes=10)
    evidence = {"checkout_id": checkout_id, "merchant_id": product.merchant_id, "total": str(cart.total), "currency": "USD", "expires_at": expires.isoformat()}
    checkout = Checkout(id=checkout_id, cart_id=cart.id, merchant_id=product.merchant_id, total=cart.total, currency="USD", checkout_hash=digest(evidence), checkout_jwt=create_checkout_jwt(evidence), expires_at=expires)
    db.add(checkout)
    db.add(ApprovalRequest(id=uid("approval"), checkout_id=checkout.id))
    cart.status = "checkout_created"
    shopping.status = "awaiting_wallet_approval"
    db.add(SessionProgress(id=uid("progress"), session_id=shopping.id, step="wallet_handoff", message="Merchant-signed checkout evidence sent to the Secure Wallet"))
    audit(db, "merchant", "checkout.jwt.created", "success", shopping.trace_id, {"checkout_id": checkout.id, "merchant_id": checkout.merchant_id})
    db.commit()
    return checkout_view(db, checkout)


def checkout_view(db: Session, checkout: Checkout) -> dict:
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout.id))
    return {"id": checkout.id, "cart_id": checkout.cart_id, "merchant_id": checkout.merchant_id, "total": as_float(checkout.total), "currency": checkout.currency, "status": checkout.status, "expires_at": iso(checkout.expires_at), "checkout_hash": checkout.checkout_hash, "merchant_evidence": "Merchant-signed Checkout JWT", "approval_status": approval.status if approval else None}


@app.get("/api/merchant/checkouts")
def list_checkouts(db: Session = Depends(get_db)):
    return [checkout_view(db, row) for row in db.scalars(select(Checkout).order_by(Checkout.created_at.desc())).all()]


@app.get("/api/merchant/orders")
def list_orders(db: Session = Depends(get_db)):
    rows = db.scalars(select(Order).order_by(Order.completed_at.desc())).all()
    return [{"id": row.id, "checkout_id": row.checkout_id, "payment_transaction_id": row.payment_transaction_id, "status": row.status, "completed_at": iso(row.completed_at)} for row in rows]


@app.post("/api/merchant/orders/complete")
def complete_order(body: OrderCompletion, db: Session = Depends(get_db)):
    payment = db.get(PaymentTransaction, body.transaction_id)
    if not payment or payment.outcome != "approved":
        raise HTTPException(status_code=409, detail="Only a validated approved payment can complete an order")
    existing = db.scalar(select(Order).where(Order.payment_transaction_id == payment.id))
    if existing:
        return {"id": existing.id, "status": existing.status, "replayed": True}
    checkout = db.get(Checkout, payment.checkout_id)
    cart = db.get(Cart, checkout.cart_id)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id))
    product = db.get(Product, item.product_id)
    if product.stock < item.quantity:
        audit(db, "merchant", "order.completion", "failure", trace_for_checkout(db, checkout), {"reason": "stock_unavailable"}, payment.id)
        db.commit()
        raise HTTPException(status_code=409, detail="Stock unavailable")
    product.stock -= item.quantity
    order = Order(id=uid("order"), checkout_id=checkout.id, payment_transaction_id=payment.id)
    db.add(order)
    checkout.status = "completed"
    cart.status = "ordered"
    shopping = db.get(ShoppingSession, cart.session_id)
    shopping.status = "completed"
    audit(db, "merchant", "order.completed", "success", shopping.trace_id, {"order_id": order.id}, payment.id)
    db.commit()
    return {"id": order.id, "status": order.status, "replayed": False}


# Seneviratne: Secure Wallet and AP2 Mandates
@app.get("/api/wallet/reviews")
def wallet_reviews(db: Session = Depends(get_db)):
    rows = db.scalars(select(Checkout).where(Checkout.status.in_(["pending_approval", "approved"])).order_by(Checkout.created_at.desc())).all()
    return [checkout_view(db, row) for row in rows]


@app.post("/api/wallet/reviews/{checkout_id}/approve")
def approve_checkout(checkout_id: str, body: ApprovalDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    credential = db.get(MockCredential, body.credential_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval or not credential or not credential.active:
        raise HTTPException(status_code=404, detail="Checkout, approval request or credential not found")
    if checkout.status == "approved":
        mandates = db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id)).all()
        return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, row) for row in mandates], "replayed": True}
    expires = checkout.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires <= now_utc():
        checkout.status = "expired"
        approval.status = "expired"
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_for_checkout(db, checkout), {"reason": "checkout_expired"})
        db.commit()
        raise HTTPException(status_code=409, detail="Checkout has expired")
    checkout_payload = {"checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash, "total": str(checkout.total), "currency": checkout.currency, "decision": "approved"}
    checkout_mandate = create_signed_mandate(db, "CheckoutMandate", checkout, checkout_payload)
    payment_payload = {"checkout_id": checkout.id, "checkout_mandate_id": checkout_mandate.id, "amount": str(checkout.total), "currency": checkout.currency, "merchant_id": checkout.merchant_id}
    payment_mandate = create_signed_mandate(db, "PaymentMandate", checkout, payment_payload)
    approval.status = "approved"
    approval.decided_at = now_utc()
    checkout.status = "approved"
    cart = db.get(Cart, checkout.cart_id)
    shopping = db.get(ShoppingSession, cart.session_id)
    shopping.status = "approved_for_payment"
    db.add(SessionProgress(id=uid("progress"), session_id=shopping.id, step="user_approved", message="The Trusted Surface recorded explicit approval of the exact terms"))
    audit(db, "secure-wallet", "checkout.approved", "success", shopping.trace_id, {"checkout_id": checkout.id, "credential": credential.masked_value})
    db.commit()
    return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, checkout_mandate), mandate_view(db, payment_mandate)], "replayed": False}


def create_signed_mandate(db: Session, mandate_type: str, checkout: Checkout, payload: dict) -> Mandate:
    mandate = Mandate(id=uid("mandate"), mandate_type=mandate_type, checkout_id=checkout.id, status="user_authorized", payload_json=json.dumps(payload, sort_keys=True), payload_hash=digest(payload))
    db.add(mandate)
    db.flush()
    db.add(Signature(id=uid("signature"), mandate_id=mandate.id, signer_role="TrustedSurface(UserAuthorized)", key_id=TRUSTED_SURFACE_KEY_ID, value=sign(payload, TRUSTED_SURFACE_SIGNING_SECRET)))
    return mandate


def mandate_view(db: Session, mandate: Mandate) -> dict:
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    return {"id": mandate.id, "type": mandate.mandate_type, "checkout_id": mandate.checkout_id, "status": mandate.status, "payload_hash": mandate.payload_hash, "signer_role": signature.signer_role if signature else None, "key_id": signature.key_id if signature else None}


@app.post("/api/wallet/reviews/{checkout_id}/reject")
def reject_checkout(checkout_id: str, body: RejectionDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval:
        raise HTTPException(status_code=404, detail="Checkout not found")
    if checkout.status == "approved":
        raise HTTPException(status_code=409, detail="An approved checkout cannot be rejected")
    checkout.status = "rejected"
    approval.status = "rejected"
    approval.decided_at = now_utc()
    audit(db, "secure-wallet", "checkout.rejected", "success", trace_for_checkout(db, checkout), {"reason": body.reason})
    db.commit()
    return {"checkout_id": checkout.id, "status": "rejected"}


@app.get("/api/wallet/mandates")
def list_mandates(db: Session = Depends(get_db)):
    return [mandate_view(db, row) for row in db.scalars(select(Mandate).order_by(Mandate.created_at.desc())).all()]


# Kamburawala: Mock Bank and Payment
@app.get("/api/bank/accounts")
def list_accounts(db: Session = Depends(get_db)):
    rows = db.scalars(select(Account)).all()
    return [{"id": row.id, "owner_id": row.owner_id, "masked_number": row.masked_number, "balance": as_float(row.balance), "limit": as_float(row.payment_limit), "currency": row.currency, "status": row.status} for row in rows]


@app.get("/api/bank/pending-mandates")
def pending_payment_mandates(db: Session = Depends(get_db)):
    rows = db.scalars(select(Mandate).where(Mandate.mandate_type == "PaymentMandate", Mandate.status == "user_authorized").order_by(Mandate.created_at.desc())).all()
    return [mandate_view(db, row) for row in rows]


@app.post("/api/bank/authorize")
def authorize_payment(body: PaymentAuthorization, db: Session = Depends(get_db)):
    mandate = db.get(Mandate, body.payment_mandate_id)
    account = db.get(Account, body.account_id)
    if not mandate or mandate.mandate_type != "PaymentMandate" or not account:
        raise HTTPException(status_code=404, detail="Payment mandate or account not found")
    payload = json.loads(mandate.payload_json)
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    checkout = db.get(Checkout, mandate.checkout_id)
    trace_id = trace_for_checkout(db, checkout)
    request_payload = {"payment_mandate_id": mandate.id, "account_id": account.id, "amount": payload["amount"], "checkout_id": checkout.id}
    request_hash = digest(request_payload)
    existing = db.scalar(select(PaymentTransaction).where(PaymentTransaction.idempotency_key == body.idempotency_key))
    if existing:
        if existing.request_hash != request_hash:
            audit(db, "mock-bank", "payment.idempotency_conflict", "failure", trace_id, {"idempotency_key": body.idempotency_key}, existing.id)
            db.commit()
            raise HTTPException(status_code=409, detail="Idempotency key was already used for a different request")
        audit(db, "mock-bank", "payment.result.replayed", existing.outcome, trace_id, {"idempotency_key": body.idempotency_key}, existing.id)
        db.commit()
        return payment_view(db, existing, replayed=True)
    amount = Decimal(payload["amount"])
    if not signature or not verify_signature(payload, signature.value) or mandate.status != "user_authorized":
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "rejected", "invalid_mandate")
    elif account.status != "active":
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "declined", "account_inactive")
    elif amount > account.payment_limit:
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "declined", "payment_limit_exceeded")
    elif amount > account.balance:
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "declined", "insufficient_funds")
    else:
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "approved", None)
        account.balance -= amount
        db.add(LedgerEntry(id=uid("ledger"), transaction_id=payment.id, account_id=account.id, amount=amount, balance_after=account.balance))
        db.add(Receipt(id=uid("receipt"), transaction_id=payment.id, reference=f"RCP-{uuid4().hex[:10].upper()}"))
        mandate.status = "consumed"
    audit(db, "mock-bank", "payment.authorization", payment.outcome, trace_id, {"reason": payment.reason, "amount": str(amount)}, payment.id)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(PaymentTransaction).where(PaymentTransaction.idempotency_key == body.idempotency_key))
        if existing and existing.request_hash == request_hash:
            return payment_view(db, existing, replayed=True)
        raise HTTPException(status_code=409, detail="Conflicting concurrent payment request")
    return payment_view(db, payment, replayed=False)


def record_payment(db: Session, checkout: Checkout, mandate: Mandate, account: Account, key: str, request_hash: str, amount: Decimal, outcome: str, reason: str | None) -> PaymentTransaction:
    payment = PaymentTransaction(id=uid("payment"), checkout_id=checkout.id, mandate_id=mandate.id, account_id=account.id, idempotency_key=key, request_hash=request_hash, amount=amount, status="completed", outcome=outcome, reason=reason)
    db.add(payment)
    db.flush()
    return payment


def payment_view(db: Session, payment: PaymentTransaction, replayed: bool) -> dict:
    receipt = db.scalar(select(Receipt).where(Receipt.transaction_id == payment.id))
    return {"id": payment.id, "checkout_id": payment.checkout_id, "amount": as_float(payment.amount), "status": payment.status, "outcome": payment.outcome, "reason": payment.reason, "idempotency_key": payment.idempotency_key, "receipt_reference": receipt.reference if receipt else None, "replayed": replayed}


@app.get("/api/bank/transactions")
def list_transactions(db: Session = Depends(get_db)):
    return [payment_view(db, row, False) for row in db.scalars(select(PaymentTransaction).order_by(PaymentTransaction.created_at.desc())).all()]


@app.get("/api/bank/ledger")
def list_ledger(db: Session = Depends(get_db)):
    rows = db.scalars(select(LedgerEntry).order_by(LedgerEntry.created_at.desc())).all()
    return [{"id": row.id, "transaction_id": row.transaction_id, "account_id": row.account_id, "amount": as_float(row.amount), "type": row.entry_type, "balance_after": as_float(row.balance_after), "created_at": iso(row.created_at)} for row in rows]


# Udeshika: Audit, monitoring and shared administration
@app.post("/api/audit/events", status_code=202)
def submit_audit_event(body: AuditSubmission, db: Session = Depends(get_db)):
    if body.outcome not in {"success", "failure", "approved", "declined", "rejected", "pending"}:
        raise HTTPException(status_code=422, detail="A recognized outcome is required")
    audit(db, body.component, body.event_type, body.outcome, body.trace_id, body.details, body.transaction_id)
    db.commit()
    return {"accepted": True}


@app.get("/api/audit/events")
def list_audit_events(trace_id: str | None = None, transaction_id: str | None = None, component: str | None = None, outcome: str | None = None, limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    stmt = select(AuditEvent)
    if trace_id:
        stmt = stmt.where(AuditEvent.trace_id == trace_id)
    if transaction_id:
        stmt = stmt.where(AuditEvent.transaction_id == transaction_id)
    if component:
        stmt = stmt.where(AuditEvent.component == component)
    if outcome:
        stmt = stmt.where(AuditEvent.outcome == outcome)
    rows = db.scalars(stmt.order_by(AuditEvent.created_at.desc()).limit(limit)).all()
    return [{"id": row.id, "trace_id": row.trace_id, "transaction_id": row.transaction_id, "component": row.component, "event_type": row.event_type, "outcome": row.outcome, "details": json.loads(row.details_json), "created_at": iso(row.created_at)} for row in rows]


@app.get("/api/health")
def all_health(db: Session = Depends(get_db)):
    db.scalar(select(func.count()).select_from(Product))
    return {name: {"status": "healthy", "owner": owner} for name, owner in {
        "shopping-agent": "Jayalath J.H.P.H.K.",
        "merchant": "Dahamsa WKMS",
        "secure-wallet": "Seneviratne MVTP",
        "audit": "Udeshika P S",
        "mock-bank": "Kamburawala K.K.D.S.V.",
    }.items()}


@app.get("/api/{component}/health")
def component_health(component: str):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "audit", "mock-bank"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    return {"component": component, "status": "healthy"}


@app.post("/api/admin/reset/{component}", dependencies=[Depends(require_admin)])
def reset_component(component: str, db: Session = Depends(get_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    if component == "audit":
        db.execute(delete(AuditEvent))
        db.commit()
        return {"component": component, "reset": True, "cascaded_components": []}
    # Demo entities form one referential chain. Resetting an upstream component
    # therefore clears the shared fixture transaction to avoid orphan evidence.
    clear_all_component_data(db)
    seed(db)
    return {"component": component, "reset": True, "cascaded_components": sorted(allowed - {component})}


@app.post("/api/admin/prepare/{component}", dependencies=[Depends(require_admin)])
def prepare_component_data(component: str, db: Session = Depends(get_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    seed(db)
    if component == "audit":
        audit(db, "audit", "demo.fixture.prepared", "success", uid("trace"), {"fixture": "audit-empty-timeline"})
        db.commit()
    return {"component": component, "sample_data_ready": True}


@app.post("/api/admin/reset-all", dependencies=[Depends(require_admin)])
def reset_all(db: Session = Depends(get_db)):
    clear_all_component_data(db)
    seed(db)
    return {"reset": True, "scenario": "A-happy-path-ready"}


@app.post("/api/admin/scenarios/{code}", dependencies=[Depends(require_admin)])
def prepare_scenario(code: str, db: Session = Depends(get_db)):
    if code not in {"A", "B", "C", "D", "E", "F"}:
        raise HTTPException(status_code=404, detail="Scenario must be A–F")
    account = db.get(Account, "account-demo")
    product = db.get(Product, "product-sony")
    settings = {
        "A": (Decimal("500.00"), Decimal("250.00"), 12, "Happy path"),
        "B": (Decimal("40.00"), Decimal("250.00"), 12, "Insufficient funds"),
        "C": (Decimal("500.00"), Decimal("50.00"), 12, "Payment limit exceeded"),
        "D": (Decimal("500.00"), Decimal("250.00"), 0, "Out of stock"),
        "E": (Decimal("500.00"), Decimal("250.00"), 12, "Idempotency replay"),
        "F": (Decimal("500.00"), Decimal("250.00"), 12, "Conflicting idempotency request"),
    }
    balance, limit, stock, label = settings[code]
    account.balance, account.payment_limit, product.stock = balance, limit, stock
    db.commit()
    return {"scenario": code, "label": label, "prepared": True}
