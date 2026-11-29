import json
import logging
import os
import re
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine, get_db
from .intent import Intent, describe, parse_followup, rank_offers
from .llm_intent import read_request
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
from .schemas import (
    ApprovalDecision,
    AuditSubmission,
    CartCreate,
    OrderCompletion,
    PaymentAuthorization,
    RejectionDecision,
    SessionCreate,
    SessionRefine,
    WalletPayment,
)
from .security import (
    TRUSTED_SURFACE_KEY_ID,
    TRUSTED_SURFACE_SIGNING_SECRET,
    create_checkout_jwt,
    decode_checkout_jwt,
    digest,
    sign,
    verify_signature,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="AgentPay Nexus API", version="0.2.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "agentpay-demo-admin")
AUDIT_TOKEN = os.getenv("AUDIT_TOKEN", "agentpay-demo-auditor")
logger = logging.getLogger("agentpay")
if os.getenv("APP_ENV", "local") != "local":
    for name, default in (("ADMIN_TOKEN", "agentpay-demo-admin"), ("AUDIT_TOKEN", "agentpay-demo-auditor"),
                          ("MERCHANT_SIGNING_SECRET", None), ("TRUSTED_SURFACE_SIGNING_SECRET", None)):
        if not os.getenv(name) or os.getenv(name) == default:
            logger.warning("%s is not set for APP_ENV=%s; a built-in demo value is being used", name, os.getenv("APP_ENV"))
SCHEMA_VERSION = "ap2-demo-0.1"
COMPONENTS = ("shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit")


def uid(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def as_float(value) -> float:
    return float(value or 0)


def iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def money(value: Decimal) -> str:
    return str(Decimal(value).quantize(Decimal("0.01")))


def trace_for_checkout(db: Session, checkout: Checkout) -> str:
    session = db.get(ShoppingSession, checkout.session_id)
    return session.trace_id if session else "trace-unknown"


# ---------------------------------------------------------------------------
# Audit helpers (Udeshika). Every event carries trace, optional transaction and
# session context, an actor, and recursively redacted details.
# ---------------------------------------------------------------------------
SENSITIVE_KEY_PARTS = ("signature", "token", "secret", "password", "jwt", "private_key")


def redact(value):
    if isinstance(value, dict):
        return {key: "[redacted]" if any(part in key.lower() for part in SENSITIVE_KEY_PARTS) else redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def audit(
    db: Session,
    component: str,
    event_type: str,
    outcome: str,
    trace_id: str,
    details: dict | None = None,
    transaction_id: str | None = None,
    actor_id: str | None = None,
    session_id: str | None = None,
) -> None:
    if session_id is None:
        session = db.scalar(select(ShoppingSession).where(ShoppingSession.trace_id == trace_id))
        session_id = session.id if session else None
    db.add(
        AuditEvent(
            id=uid("evt"),
            trace_id=trace_id,
            transaction_id=transaction_id,
            session_id=session_id,
            actor_id=actor_id or component,
            component=component,
            event_type=event_type,
            outcome=outcome,
            details_json=json.dumps(redact(details or {}), sort_keys=True, default=str),
        )
    )


def require_admin(x_admin_token: str | None = Header(default=None), db: Session = Depends(get_db)) -> None:
    if x_admin_token != ADMIN_TOKEN:
        audit(db, "admin", "admin.access.denied", "rejected", uid("trace"), {"token_supplied": x_admin_token is not None}, actor_id="unknown")
        db.commit()
        raise HTTPException(status_code=403, detail="Authorized demo administrator required")


def require_auditor(x_audit_token: str | None = Header(default=None), db: Session = Depends(get_db)) -> None:
    if x_audit_token != AUDIT_TOKEN:
        audit(db, "audit", "audit.search.denied", "rejected", uid("trace"), {"token_supplied": x_audit_token is not None}, actor_id="unknown")
        db.commit()
        raise HTTPException(status_code=403, detail="Audit-search role required")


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
        db.add(Account(id="account-demo", owner_id="shopper-demo", masked_number="•••• 4242", balance=Decimal("500.00"), payment_limit=Decimal("250.00"), daily_limit=Decimal("1000.00")))
        db.flush()
    if not db.get(MockCredential, "credential-demo"):
        db.add(MockCredential(id="credential-demo", owner_id="shopper-demo", account_id="account-demo", label="Demo approval credential", masked_value="credential •••• 7A2F"))
    db.commit()


def clear_all_component_data(db: Session) -> None:
    for model in [Receipt, LedgerEntry, PaymentTransaction, Signature, Mandate, ApprovalRequest, Order, Checkout, CartItem, Cart, SessionProgress, ShoppingRequest, ShoppingSession, MockCredential, Account, Product]:
        # AuditEvent is intentionally excluded: audit history is append-only.
        db.execute(delete(model))
    db.commit()


@app.get("/healthz", include_in_schema=False)
def liveness():
    """Liveness probe: the process is up. Does not touch the database."""
    return {"status": "ok"}


@app.get("/readyz", include_in_schema=False)
def readiness(db: Session = Depends(get_db)):
    """Readiness probe: the database answers a trivial query."""
    try:
        db.scalar(select(func.count()).select_from(Product))
    except Exception:  # noqa: BLE001 - any storage failure means not ready
        raise HTTPException(status_code=503, detail="Database not reachable")
    return {"status": "ready"}


@app.get("/api")
def api_root():
    return {"name": "AgentPay Nexus", "version": "0.2.0", "mode": "mock-data reference implementation"}


# ===========================================================================
# Jayalath: Conversational Shopping Agent
# ===========================================================================
def interpret_intent(query: str, constraints: dict) -> tuple[Intent, dict]:
    """Interpretation of the request: product words, price limits, sort order and quantity. Read by Claude when
    AGENT_LLM=anthropic (app/llm_intent.py), otherwise, or if the AI is unavailable, by the rules in app/intent.py."""
    reading = read_request(query)
    return reading.intent, {**constraints, **reading.intent.as_constraints(), "interpreter": reading.interpreter, "interpreter_note": reading.note}


def agent_search(db: Session, intent: Intent, budget: Decimal) -> tuple[list[tuple[Product, list[str]]], dict | None]:
    """Ask the Merchant catalogue (its existing search, unchanged), then the agent applies the price limits,
    quantity, skipped offers and ranking. When nothing fits, work out the closest thing to suggest."""
    limit = min(budget, intent.max_price) if intent.max_price is not None else budget
    candidates = search_catalogue(db, intent.search_words, None)
    ranked = rank_offers(candidates, intent, limit)
    if ranked or not intent.terms:
        return ranked, None
    relaxed = Intent(keywords=intent.keywords, terms=intent.terms, quantity=intent.quantity, required=intent.required)
    wider = rank_offers(candidates, relaxed, Decimal("1e12"))
    if wider:
        cheapest = min((product for product, _ in wider), key=lambda product: product.price)
        return [], {"reason": "closest_match", "product_id": cheapest.id, "name": cheapest.name, "unit_price": as_float(cheapest.price),
                    "budget_needed": as_float(cheapest.price * intent.quantity)}
    examples = [product.name for product in search_catalogue(db, [], None)[:3]]
    return [], {"reason": "not_sold", "examples": examples}


def session_result(session: ShoppingSession, intent: Intent, ranked: list, suggestion: dict | None, query: str) -> dict:
    return {
        "id": session.id, "trace_id": session.trace_id, "status": session.status, "budget": as_float(session.budget),
        "query": query, "constraints": json.loads(session.constraints_json), "quantity": intent.quantity,
        "understood": describe(intent, session.budget), "total_matches": len(ranked), "suggestion": suggestion,
        "products": [{**product_view(product), "matched": matched} for product, matched in ranked],
    }


def record_search(db: Session, session: ShoppingSession, intent: Intent, ranked: list, step: str, prefix: str = "") -> None:
    session.status = "offers_ready" if ranked else "no_matches"
    if ranked:
        add_progress(db, session, step, f"{prefix}{len(ranked)} matching product(s) found ({describe(intent, session.budget)})")
    else:
        add_progress(db, session, "no_matches", f"{prefix}No catalogue item matches ({describe(intent, session.budget)}); refine the request")


def add_progress(db: Session, session: ShoppingSession, step: str, message: str) -> None:
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, trace_id=session.trace_id, step=step, message=message))


def product_view(row: Product) -> dict:
    return {"id": row.id, "merchant_id": row.merchant_id, "name": row.name, "description": row.description, "price": as_float(row.price), "currency": row.currency, "stock": row.stock}


@app.post("/api/shopping/sessions", status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)):
    intent, interpreted = interpret_intent(body.query, body.constraints)
    if not intent.keywords:
        trace_id = uid("trace")
        audit(db, "shopping-agent", "shopping.request.unclear", "rejected", trace_id, {"query": body.query}, actor_id=body.shopper_id)
        db.commit()
        raise HTTPException(status_code=422, detail="Please describe the product you want (for example: 'wireless headphones').")
    session = ShoppingSession(
        id=uid("session"), shopper_id=body.shopper_id, trace_id=uid("trace"), budget=body.budget, status="searching",
        original_intent=body.query, constraints_json=json.dumps(interpreted, sort_keys=True),
    )
    db.add(session)
    db.flush()
    db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=body.query, constraints_json=json.dumps(interpreted, sort_keys=True)))
    audit(db, "shopping-agent", "shopping.request.captured", "success", session.trace_id, {"budget": str(body.budget), **intent.as_constraints()}, actor_id=body.shopper_id, session_id=session.id)
    ranked, suggestion = agent_search(db, intent, body.budget)
    record_search(db, session, intent, ranked, "catalogue_search")
    audit(db, "shopping-agent", "shopping.progress.updated", "success", session.trace_id, {"status": session.status, "matches": len(ranked)}, session_id=session.id)
    db.commit()
    return session_result(session, intent, ranked, suggestion, body.query)


@app.post("/api/shopping/sessions/{session_id}/refine")
def refine_session(session_id: str, body: SessionRefine, db: Session = Depends(get_db)):
    """A follow-up in the same conversation refines the last search. Returns refined=false when the message is a
    new request instead, so the client starts a new session."""
    session = db.get(ShoppingSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Shopping session not found")
    if session.status not in {"offers_ready", "no_matches"}:
        raise HTTPException(status_code=409, detail="This request has already moved to checkout; start a new request")
    stored = json.loads(session.constraints_json)
    current = Intent.from_constraints(stored)
    shown, _ = agent_search(db, current, session.budget)
    top = (shown[0][0].id, shown[0][0].price) if shown else None
    refined = parse_followup(body.message, current, top)
    if refined is None:
        return {"refined": False}
    session.constraints_json = json.dumps({**stored, **refined.as_constraints()}, sort_keys=True)
    db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=body.message, constraints_json=session.constraints_json))
    ranked, suggestion = agent_search(db, refined, session.budget)
    record_search(db, session, refined, ranked, "refined", f'Refined with "{body.message}": ')
    audit(db, "shopping-agent", "shopping.request.refined", "success", session.trace_id, {"message": body.message, **refined.as_constraints(), "matches": len(ranked)}, actor_id=session.shopper_id, session_id=session.id)
    db.commit()
    return {"refined": True, **session_result(session, refined, ranked, suggestion, body.message)}


@app.get("/api/shopping/sessions")
def list_sessions(db: Session = Depends(get_db)):
    rows = db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc())).all()
    return [{"id": row.id, "trace_id": row.trace_id, "status": row.status, "budget": as_float(row.budget), "original_intent": row.original_intent,
             "constraints": json.loads(row.constraints_json or "{}"), "created_at": iso(row.created_at)} for row in rows]


def progress_rows(db: Session, session_id: str) -> list[SessionProgress]:
    return list(db.scalars(select(SessionProgress).where(SessionProgress.session_id == session_id).order_by(SessionProgress.created_at)).all())


def progress_view(row: SessionProgress) -> dict:
    return {"step": row.step, "message": row.message, "trace_id": row.trace_id, "created_at": iso(row.created_at)}


PAYMENT_REASONS = {
    "insufficient_funds": "insufficient funds", "payment_limit_exceeded": "over the per-payment limit",
    "daily_limit_exceeded": "over the daily limit", "account_inactive": "the account is not active",
}


def payment_steps(db: Session, session_id: str) -> list[dict]:
    """The Mock Bank's decisions on this session's checkouts, read-only, so the shopper sees payment progress too (FR-03).
    The Bank records every approved or declined payment; evidence that fails its checks is rejected before any
    transaction exists, and the Wallet shows that rejection to the shopper."""
    rows = db.execute(
        select(PaymentTransaction, Checkout.session_id).join(Checkout, PaymentTransaction.checkout_id == Checkout.id)
        .where(Checkout.session_id == session_id).order_by(PaymentTransaction.created_at)
    ).all()
    session = db.get(ShoppingSession, session_id)
    steps = []
    for payment, _ in rows:
        approved = payment.outcome == "approved"
        reason = PAYMENT_REASONS.get(payment.reason or "", (payment.reason or "no reason given").replace("_", " "))
        steps.append({
            "step": "payment_approved" if approved else "payment_declined",
            "message": f"Mock Bank approved the payment of {money(payment.amount)} {payment.currency}" if approved
            else f"Mock Bank declined the payment of {money(payment.amount)} {payment.currency}: {reason}",
            "trace_id": session.trace_id if session else None, "created_at": iso(payment.created_at),
        })
    return steps


def timeline(db: Session, session_id: str) -> list[dict]:
    """Agent progress steps plus the bank's payment decisions, oldest first."""
    steps = [progress_view(row) for row in progress_rows(db, session_id)] + payment_steps(db, session_id)
    return sorted(steps, key=lambda step: step["created_at"] or "")


@app.get("/api/shopping/sessions/{session_id}/progress")
def session_progress(session_id: str, db: Session = Depends(get_db)):
    return timeline(db, session_id)


# Live progress (UML ProgressStream). Server-Sent Events: one "progress" event per new step, a "status" event when
# the session status changes, then "end" once the purchase is completed (or "timeout"). Each progress event has an
# id, so a browser that reconnects (Last-Event-ID) only receives the steps it missed.
STREAM_POLL_SECONDS = 0.5
STREAM_KEEPALIVE_SECONDS = 15
STREAM_END_STATUSES = {"completed"}


def sse(event: str, data: dict, event_id: int | None = None) -> str:
    head = f"id: {event_id}\n" if event_id is not None else ""
    return f"{head}event: {event}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n"


@app.get("/api/shopping/sessions/{session_id}/events", response_class=StreamingResponse,
         responses={200: {"content": {"text/event-stream": {}}, "description": "Server-Sent Events stream of session progress"}})
def session_events(session_id: str, timeout: int = Query(default=300, ge=1, le=900), last_event_id: str | None = Header(default=None)):
    with SessionLocal() as db:
        if not db.get(ShoppingSession, session_id):
            raise HTTPException(status_code=404, detail="Shopping session not found")
    start = int(last_event_id) if last_event_id and last_event_id.isdigit() else 0

    def stream():
        sent, status, deadline = start, None, time.monotonic() + timeout
        last_write = time.monotonic()
        yield "retry: 3000\n\n"  # browsers reconnect after 3 s if the connection drops
        while True:
            with SessionLocal() as db:
                session = db.get(ShoppingSession, session_id)
                rows = timeline(db, session_id)
            for index, row in enumerate(rows[sent:], start=sent + 1):
                yield sse("progress", row, index)
                last_write = time.monotonic()
            sent = max(sent, len(rows))
            if session is None:
                yield sse("end", {"status": "deleted"})
                return
            if session.status != status:
                status = session.status
                yield sse("status", {"status": status, "steps": sent})
                last_write = time.monotonic()
            if status in STREAM_END_STATUSES:
                yield sse("end", {"status": status})
                return
            if time.monotonic() >= deadline:
                yield sse("timeout", {"status": status})
                return
            if time.monotonic() - last_write >= STREAM_KEEPALIVE_SECONDS:
                yield ": keep-alive\n\n"  # comment line keeps proxies from closing an idle stream
                last_write = time.monotonic()
            time.sleep(STREAM_POLL_SECONDS)

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def prepare_mandate_contents(db: Session, checkout: Checkout) -> list[Mandate]:
    """Shopping Agent assembles unsigned CheckoutMandate and PaymentMandate content from the Checkout JWT."""
    existing = db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id).order_by(Mandate.created_at)).all()
    if existing:
        return list(existing)
    evidence = decode_checkout_jwt(checkout.checkout_jwt) or {}
    expires = aware(checkout.expires_at)
    checkout_content = {
        "schema_version": SCHEMA_VERSION, "type": "CheckoutMandate", "checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash,
        "merchant_id": checkout.merchant_id, "items": evidence.get("items", []), "total": money(checkout.total), "currency": checkout.currency,
        "expires_at": expires.isoformat(),
    }
    checkout_mandate = Mandate(id=uid("mandate"), mandate_type="CheckoutMandate", checkout_id=checkout.id, checkout_hash=checkout.checkout_hash, expires_at=expires, status="prepared", payload_json=json.dumps(checkout_content, sort_keys=True), payload_hash=digest(checkout_content))
    payment_content = {
        "schema_version": SCHEMA_VERSION, "type": "PaymentMandate", "checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash,
        "checkout_mandate_id": checkout_mandate.id, "merchant_id": checkout.merchant_id, "amount": money(checkout.total), "currency": checkout.currency,
        "expires_at": expires.isoformat(),
    }
    payment_mandate = Mandate(id=uid("mandate"), mandate_type="PaymentMandate", checkout_id=checkout.id, checkout_hash=checkout.checkout_hash, expires_at=expires, status="prepared", payload_json=json.dumps(payment_content, sort_keys=True), payload_hash=digest(payment_content))
    db.add_all([checkout_mandate, payment_mandate])
    return [checkout_mandate, payment_mandate]


@app.post("/api/shopping/checkouts/{checkout_id}/mandate-contents", status_code=201)
def request_trusted_surface_review(checkout_id: str, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    if not checkout:
        raise HTTPException(status_code=404, detail="Checkout not found")
    if checkout.status != "pending_approval":
        raise HTTPException(status_code=409, detail=f"Checkout is {checkout.status}; mandate content can only be prepared for a pending review")
    if not decode_checkout_jwt(checkout.checkout_jwt):
        audit(db, "shopping-agent", "mandate.content.prepared", "failure", trace_for_checkout(db, checkout), {"reason": "invalid_checkout_jwt"})
        db.commit()
        raise HTTPException(status_code=409, detail="Merchant Checkout JWT is invalid")
    mandates = prepare_mandate_contents(db, checkout)
    session = db.get(ShoppingSession, checkout.session_id)
    add_progress(db, session, "wallet_handoff", "Shopping Agent prepared mandate content and requested Trusted Surface review")
    audit(db, "shopping-agent", "mandate.content.prepared", "success", session.trace_id, {"checkout_id": checkout.id})
    db.commit()
    return {"checkout_id": checkout.id, "mandates": [mandate_view(db, row) for row in mandates]}


@app.post("/api/shopping/checkouts/{checkout_id}/checkout-mandate")
def submit_checkout_mandate(checkout_id: str, db: Session = Depends(get_db)):
    """Shopping Agent relays the user-authorized CheckoutMandate to the Merchant and reports the result to the Wallet."""
    checkout = db.get(Checkout, checkout_id)
    if not checkout:
        raise HTTPException(status_code=404, detail="Checkout not found")
    mandate = db.scalar(select(Mandate).where(Mandate.checkout_id == checkout.id, Mandate.mandate_type == "CheckoutMandate"))
    if not mandate or mandate.status not in {"user_authorized", "merchant_verified"}:
        raise HTTPException(status_code=409, detail="No user-authorized CheckoutMandate is available")
    accepted, reason = verify_checkout_mandate(db, checkout, mandate)
    session = db.get(ShoppingSession, checkout.session_id)
    add_progress(db, session, "checkout_mandate", "Merchant accepted the CheckoutMandate" if accepted else f"Merchant rejected the CheckoutMandate: {reason}")
    audit(db, "shopping-agent", "checkout_mandate.result.notified", "success" if accepted else "failure", session.trace_id, {"checkout_id": checkout.id, "reason": reason})
    db.commit()
    if not accepted:
        raise HTTPException(status_code=409, detail=f"CheckoutMandate rejected by Merchant: {reason}; a fresh review is required")
    return {"checkout_id": checkout.id, "checkout_mandate_id": mandate.id, "status": "accepted"}


# ===========================================================================
# Dahamsa: Merchant and Cart
# ===========================================================================
def search_catalogue(db: Session, keywords: list[str], max_price: Decimal | None) -> list[Product]:
    stmt = select(Product).where(Product.active.is_(True))
    if keywords:
        stmt = stmt.where(or_(*[or_(Product.name.ilike(f"%{word}%"), Product.description.ilike(f"%{word}%")) for word in keywords]))
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)
    rows = db.scalars(stmt.order_by(Product.price)).all()
    score = lambda row: sum(word in f"{row.name} {row.description}".lower() for word in keywords)
    return sorted(rows, key=lambda row: -score(row))


@app.get("/api/products")
def list_products(q: str = "", max_price: Decimal | None = None, db: Session = Depends(get_db)):
    keywords = [word for word in re.findall(r"[a-z0-9]+", q.lower()) if len(word) >= 3]
    return [product_view(row) for row in search_catalogue(db, keywords, max_price)]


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
    add_progress(db, shopping, "cart_created", f"{product.name} added to the merchant cart")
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
    items = [{"product_id": product.id, "name": product.name, "quantity": item.quantity, "unit_price": money(item.unit_price)}]
    evidence = {"checkout_id": checkout_id, "merchant_id": product.merchant_id, "session_id": shopping.id, "items": items, "total": money(cart.total), "currency": "USD", "expires_at": expires.isoformat()}
    checkout = Checkout(
        id=checkout_id, cart_id=cart.id, session_id=shopping.id, product_id=product.id, quantity=item.quantity, unit_price=item.unit_price,
        merchant_id=product.merchant_id, total=cart.total, currency="USD", checkout_hash=digest(evidence), checkout_jwt=create_checkout_jwt(evidence), expires_at=expires,
    )
    db.add(checkout)
    db.flush()  # the approval request references the checkout row, so insert it first
    db.add(ApprovalRequest(id=uid("approval"), checkout_id=checkout.id))
    cart.status = "checkout_created"
    shopping.status = "awaiting_wallet_approval"
    add_progress(db, shopping, "checkout_created", "Merchant created an expiring checkout and signed the Checkout JWT")
    audit(db, "merchant", "checkout.jwt.created", "success", shopping.trace_id, {"checkout_id": checkout.id, "merchant_id": checkout.merchant_id})
    db.commit()
    return checkout_view(db, checkout)


def verify_checkout_evidence(checkout: Checkout) -> tuple[bool, str | None, dict]:
    """Verify the merchant-signed Checkout JWT against the stored checkout (signature, binding, expiry)."""
    payload = decode_checkout_jwt(checkout.checkout_jwt)
    if payload is None:
        return False, "invalid_checkout_signature", {}
    if payload.get("checkout_id") != checkout.id or digest(payload) != checkout.checkout_hash:
        return False, "checkout_binding_mismatch", payload
    if Decimal(payload.get("total", "0")) != checkout.total or payload.get("merchant_id") != checkout.merchant_id:
        return False, "checkout_terms_changed", payload
    if aware(checkout.expires_at) <= now_utc():
        return False, "checkout_expired", payload
    return True, None, payload


def checkout_view(db: Session, checkout: Checkout) -> dict:
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout.id))
    session = db.get(ShoppingSession, checkout.session_id)
    verified, reason, payload = verify_checkout_evidence(checkout)
    return {
        "id": checkout.id, "cart_id": checkout.cart_id, "session_id": checkout.session_id, "merchant_id": checkout.merchant_id,
        "items": payload.get("items", []), "total": as_float(checkout.total), "currency": checkout.currency, "status": checkout.status,
        "expires_at": iso(checkout.expires_at), "checkout_hash": checkout.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT", "evidence_verified": verified, "evidence_problem": reason,
        "constraints": json.loads(session.constraints_json) if session else {}, "original_intent": session.original_intent if session else "",
        "budget": as_float(session.budget) if session else None,
        "approval_status": approval.status if approval else None,
    }


def verify_checkout_mandate(db: Session, checkout: Checkout, mandate: Mandate) -> tuple[bool, str | None]:
    """Merchant verifies the user-authorized CheckoutMandate against its own signed Checkout JWT."""
    trace_id = trace_for_checkout(db, checkout)
    if mandate.status == "merchant_verified":
        return True, None
    payload = json.loads(mandate.payload_json)
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    evidence_ok, evidence_reason, _ = verify_checkout_evidence(checkout)
    reason = None
    if mandate.mandate_type != "CheckoutMandate" or mandate.status != "user_authorized":
        reason = "mandate_not_user_authorized"
    elif not signature or not verify_signature(payload, signature.value):
        reason = "invalid_mandate_signature"
    elif not evidence_ok:
        reason = evidence_reason
    elif payload.get("checkout_hash") != checkout.checkout_hash or payload.get("checkout_id") != checkout.id:
        reason = "checkout_hash_mismatch"
    elif Decimal(payload.get("total", "0")) != checkout.total:
        reason = "checkout_terms_changed"
    if reason:
        audit(db, "merchant", "checkout_mandate.verified", "failure", trace_id, {"checkout_id": checkout.id, "reason": reason})
        return False, reason
    mandate.status = "merchant_verified"
    checkout.status = "mandate_verified"
    audit(db, "merchant", "checkout_mandate.verified", "success", trace_id, {"checkout_id": checkout.id})
    return True, None


@app.get("/api/merchant/checkouts")
def list_checkouts(db: Session = Depends(get_db)):
    return [checkout_view(db, row) for row in db.scalars(select(Checkout).order_by(Checkout.created_at.desc())).all()]


@app.get("/api/merchant/orders")
def list_orders(db: Session = Depends(get_db)):
    rows = db.scalars(select(Order).order_by(Order.completed_at.desc())).all()
    return [{"id": row.id, "checkout_id": row.checkout_id, "payment_transaction_id": row.payment_transaction_id, "status": row.status, "completed_at": iso(row.completed_at)} for row in rows]


def validate_payment_result(db: Session, payment: PaymentTransaction | None) -> tuple[Checkout | None, str | None]:
    """Merchant treats the payment result as untrusted: binding, amount, currency and status must all match."""
    if not payment:
        return None, "unknown_transaction"
    checkout = db.get(Checkout, payment.checkout_id)
    mandate = db.get(Mandate, payment.mandate_id)
    if not checkout or not mandate:
        return checkout, "unknown_checkout_or_mandate"
    if payment.outcome != "approved":
        return checkout, f"payment_{payment.outcome}"
    if mandate.checkout_id != checkout.id or json.loads(mandate.payload_json).get("checkout_hash") != checkout.checkout_hash:
        return checkout, "checkout_binding_mismatch"
    if payment.amount != checkout.total or payment.currency != checkout.currency:
        return checkout, "amount_or_currency_mismatch"
    if checkout.status not in {"mandate_verified", "completed"}:
        return checkout, "checkout_mandate_not_verified"
    return checkout, None


def complete_order_for_payment(db: Session, transaction_id: str) -> dict:
    payment = db.get(PaymentTransaction, transaction_id)
    checkout, problem = validate_payment_result(db, payment)
    if problem:
        if checkout:
            audit(db, "merchant", "order.payment_result.invalid", "failure", trace_for_checkout(db, checkout), {"reason": problem}, transaction_id)
            db.commit()
        raise HTTPException(status_code=409, detail=f"Only a validated approved payment can complete an order ({problem})")
    existing = db.scalar(select(Order).where(Order.payment_transaction_id == payment.id))
    if existing:
        return {"id": existing.id, "status": existing.status, "replayed": True}
    product = db.get(Product, checkout.product_id)
    if product.stock < checkout.quantity:
        audit(db, "merchant", "order.completion", "failure", trace_for_checkout(db, checkout), {"reason": "stock_unavailable"}, payment.id)
        db.commit()
        raise HTTPException(status_code=409, detail="Stock unavailable")
    product.stock -= checkout.quantity
    order = Order(id=uid("order"), checkout_id=checkout.id, payment_transaction_id=payment.id)
    db.add(order)
    checkout.status = "completed"
    cart = db.get(Cart, checkout.cart_id)
    cart.status = "ordered"
    shopping = db.get(ShoppingSession, checkout.session_id)
    shopping.status = "completed"
    add_progress(db, shopping, "order_completed", "Merchant validated the payment result and completed the order")
    audit(db, "merchant", "order.completed", "success", shopping.trace_id, {"order_id": order.id}, payment.id)
    db.commit()
    return {"id": order.id, "status": order.status, "replayed": False}


@app.post("/api/merchant/orders/complete")
def complete_order(body: OrderCompletion, db: Session = Depends(get_db)):
    return complete_order_for_payment(db, body.transaction_id)


# ===========================================================================
# Seneviratne: Secure Wallet and AP2 Mandates
# ===========================================================================
@app.get("/api/wallet/reviews")
def wallet_reviews(db: Session = Depends(get_db)):
    rows = db.scalars(select(Checkout).where(Checkout.status.in_(["pending_approval", "approved", "mandate_verified"])).order_by(Checkout.created_at.desc())).all()
    return [checkout_view(db, row) for row in rows]


@app.post("/api/wallet/reviews/{checkout_id}/approve")
def approve_checkout(checkout_id: str, body: ApprovalDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    credential = db.get(MockCredential, body.credential_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval or not credential or not credential.active:
        raise HTTPException(status_code=404, detail="Checkout, approval request or credential not found")
    mandates = db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id).order_by(Mandate.created_at)).all()
    if checkout.status in {"approved", "mandate_verified"} and approval.status == "approved":
        return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, row) for row in mandates], "replayed": True}
    trace_id = trace_for_checkout(db, checkout)
    if checkout.status != "pending_approval" or approval.status != "pending":
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_id, {"reason": f"checkout_{checkout.status}"})
        db.commit()
        raise HTTPException(status_code=409, detail=f"Checkout is {checkout.status}; a fresh review is required")
    evidence_ok, reason, terms = verify_checkout_evidence(checkout)
    if not evidence_ok:
        if reason == "checkout_expired":
            checkout.status = "expired"
            approval.status = "expired"
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_id, {"reason": reason})
        db.commit()
        raise HTTPException(status_code=409, detail="Checkout has expired" if reason == "checkout_expired" else f"Checkout evidence is invalid ({reason})")
    prepared = {row.mandate_type: row for row in mandates if row.status == "prepared"}
    if set(prepared) != {"CheckoutMandate", "PaymentMandate"} or any(row.checkout_hash != checkout.checkout_hash for row in prepared.values()):
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_id, {"reason": "mandate_content_not_prepared"})
        db.commit()
        raise HTTPException(status_code=409, detail="The Shopping Agent has not prepared mandate content for this checkout")
    session = db.get(ShoppingSession, checkout.session_id)
    if credential.owner_id != session.shopper_id:
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_id, {"reason": "credential_not_owned"})
        db.commit()
        raise HTTPException(status_code=409, detail="The selected credential does not belong to the shopper")
    approved_at = now_utc()
    checkout_mandate, payment_mandate = prepared["CheckoutMandate"], prepared["PaymentMandate"]
    sign_mandate(db, checkout_mandate, {"user_decision": "approved", "approved_at": approved_at.isoformat()})
    payment_mandate.credential_id = credential.id
    sign_mandate(db, payment_mandate, {"credential_id": credential.id, "approved_at": approved_at.isoformat()})
    approval.status = "approved"
    approval.decided_at = approved_at
    approval.presented_summary = json.dumps({"items": terms.get("items"), "merchant_id": terms.get("merchant_id"), "total": terms.get("total"), "currency": terms.get("currency"), "expires_at": terms.get("expires_at"), "constraints": json.loads(session.constraints_json)}, sort_keys=True)
    checkout.status = "approved"
    session.status = "approved_for_payment"
    add_progress(db, session, "user_approved", "The Trusted Surface recorded explicit approval of the exact terms")
    audit(db, "secure-wallet", "checkout.approved", "success", session.trace_id, {"checkout_id": checkout.id, "credential": credential.masked_value}, actor_id=session.shopper_id)
    db.commit()
    return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, checkout_mandate), mandate_view(db, payment_mandate)], "replayed": False}


def sign_mandate(db: Session, mandate: Mandate, approval_fields: dict) -> None:
    """Trusted Surface obtains a user-authorized signature over the prepared content plus the approval fields."""
    payload = {**json.loads(mandate.payload_json), **approval_fields}
    mandate.payload_json = json.dumps(payload, sort_keys=True)
    mandate.payload_hash = digest(payload)
    mandate.status = "user_authorized"
    db.add(Signature(id=uid("signature"), mandate_id=mandate.id, signer_role="TrustedSurface(UserAuthorized)", key_id=TRUSTED_SURFACE_KEY_ID, value=sign(payload, TRUSTED_SURFACE_SIGNING_SECRET)))


def mandate_view(db: Session, mandate: Mandate) -> dict:
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    return {
        "id": mandate.id, "type": mandate.mandate_type, "checkout_id": mandate.checkout_id, "status": mandate.status, "schema_version": mandate.schema_version,
        "payload_hash": mandate.payload_hash, "checkout_hash": mandate.checkout_hash, "expires_at": iso(mandate.expires_at), "credential_id": mandate.credential_id,
        "signer_role": signature.signer_role if signature else None, "key_id": signature.key_id if signature else None,
    }


@app.post("/api/wallet/reviews/{checkout_id}/reject")
def reject_checkout(checkout_id: str, body: RejectionDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval:
        raise HTTPException(status_code=404, detail="Checkout not found")
    if checkout.status in {"approved", "mandate_verified", "completed"}:
        raise HTTPException(status_code=409, detail="An approved checkout cannot be rejected")
    checkout.status = "rejected"
    approval.status = "rejected"
    approval.decided_at = now_utc()
    for mandate in db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id, Mandate.status == "prepared")).all():
        mandate.status = "void"
    session = db.get(ShoppingSession, checkout.session_id)
    audit(db, "secure-wallet", "checkout.rejected", "success", trace_for_checkout(db, checkout), {"reason": body.reason}, actor_id=session.shopper_id if session else None)
    db.commit()
    return {"checkout_id": checkout.id, "status": "rejected"}


@app.get("/api/wallet/mandates")
def list_mandates(db: Session = Depends(get_db)):
    rows = db.scalars(select(Mandate).where(Mandate.status != "prepared").order_by(Mandate.created_at.desc())).all()
    return [mandate_view(db, row) for row in rows]


@app.post("/api/wallet/payments")
def wallet_submit_payment(body: WalletPayment, db: Session = Depends(get_db)):
    """Wallet submits the PaymentMandate to the Mock Bank, receives the result and forwards an approved result to the Merchant."""
    payment = authorize_payment_core(db, body.payment_mandate_id, body.account_id, body.idempotency_key)
    order, forward_error = None, None
    if payment["outcome"] == "approved":
        try:
            order = complete_order_for_payment(db, payment["id"])
        except HTTPException as error:
            forward_error = error.detail
    return {"payment": payment, "order": order, "forward_error": forward_error}


@app.post("/api/wallet/payments/{transaction_id}/forward")
def wallet_forward_result(transaction_id: str, db: Session = Depends(get_db)):
    return complete_order_for_payment(db, transaction_id)


# ===========================================================================
# Kamburawala: Mock Bank and Payment
# ===========================================================================
@app.get("/api/bank/accounts")
def list_accounts(db: Session = Depends(get_db)):
    rows = db.scalars(select(Account)).all()
    return [{"id": row.id, "owner_id": row.owner_id, "masked_number": row.masked_number, "balance": as_float(row.balance), "limit": as_float(row.payment_limit), "daily_limit": as_float(row.daily_limit), "currency": row.currency, "status": row.status} for row in rows]


@app.get("/api/bank/pending-mandates")
def pending_payment_mandates(db: Session = Depends(get_db)):
    rows = db.scalars(select(Mandate).where(Mandate.mandate_type == "PaymentMandate", Mandate.status == "user_authorized").order_by(Mandate.created_at.desc())).all()
    return [mandate_view(db, row) for row in rows]


def verify_payment_evidence(db: Session, mandate: Mandate, account: Account) -> tuple[str | None, Checkout | None, dict]:
    """Schema, signature, expiry, identity, checkout binding and constraints — before any key claim or debit."""
    payload = json.loads(mandate.payload_json)
    checkout = db.get(Checkout, mandate.checkout_id)
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    if payload.get("schema_version") != SCHEMA_VERSION or payload.get("type") != "PaymentMandate":
        return "unsupported_schema", checkout, payload
    if mandate.status not in {"user_authorized", "consumed", "used"}:
        return "mandate_not_user_authorized", checkout, payload
    if not signature or not verify_signature(payload, signature.value):
        return "invalid_mandate_signature", checkout, payload
    if not checkout or payload.get("checkout_id") != checkout.id or payload.get("checkout_hash") != checkout.checkout_hash:
        return "checkout_binding_mismatch", checkout, payload
    if Decimal(payload.get("amount", "0")) != checkout.total or payload.get("currency") != checkout.currency:
        return "amount_or_currency_mismatch", checkout, payload
    if datetime.fromisoformat(payload["expires_at"]) <= now_utc():
        return "mandate_expired", checkout, payload
    checkout_mandate = db.get(Mandate, payload.get("checkout_mandate_id"))
    if not checkout_mandate or checkout_mandate.status != "merchant_verified":
        return "checkout_mandate_not_verified", checkout, payload
    credential = db.get(MockCredential, payload.get("credential_id"))
    if not credential or not credential.active or credential.account_id != account.id:
        return "credential_not_owned", checkout, payload
    return None, checkout, payload


def authorize_payment_core(db: Session, mandate_id: str, account_id: str, idempotency_key: str) -> dict:
    mandate = db.get(Mandate, mandate_id)
    account = db.get(Account, account_id)
    if not mandate or mandate.mandate_type != "PaymentMandate" or not account:
        raise HTTPException(status_code=404, detail="Payment mandate or account not found")
    problem, checkout, payload = verify_payment_evidence(db, mandate, account)
    trace_id = trace_for_checkout(db, checkout) if checkout else "trace-unknown"
    if problem:
        audit(db, "mock-bank", "payment.evidence.rejected", "rejected", trace_id, {"reason": problem, "payment_mandate_id": mandate.id})
        db.commit()
        raise HTTPException(status_code=422, detail=f"Payment evidence rejected ({problem}); no debit was made")
    request_payload = {"payment_mandate_id": mandate.id, "account_id": account.id, "amount": payload["amount"], "checkout_id": checkout.id}
    request_hash = digest(request_payload)
    existing = db.scalar(select(PaymentTransaction).where(PaymentTransaction.idempotency_key == idempotency_key))
    if existing:
        if existing.request_hash != request_hash:
            audit(db, "mock-bank", "payment.idempotency_conflict", "failure", trace_id, {"idempotency_key": idempotency_key}, existing.id)
            db.commit()
            raise HTTPException(status_code=409, detail="Idempotency key was already used for a different request")
        audit(db, "mock-bank", "payment.result.replayed", existing.outcome, trace_id, {"idempotency_key": idempotency_key}, existing.id)
        db.commit()
        return payment_view(db, existing, replayed=True)
    used = db.scalar(select(PaymentTransaction).where(PaymentTransaction.mandate_id == mandate.id))
    if used:
        audit(db, "mock-bank", "payment.mandate_already_used", "failure", trace_id, {"previous_outcome": used.outcome}, used.id)
        db.commit()
        raise HTTPException(status_code=409, detail="Payment mandate was already used; a new approval is required")
    amount = Decimal(payload["amount"])
    day_start = now_utc().replace(hour=0, minute=0, second=0, microsecond=0)
    spent_today = db.scalar(select(func.coalesce(func.sum(PaymentTransaction.amount), 0)).where(PaymentTransaction.account_id == account.id, PaymentTransaction.outcome == "approved", PaymentTransaction.created_at >= day_start)) or Decimal("0")
    args = (db, checkout, mandate, account, idempotency_key, request_hash, amount)
    if account.status != "active":
        payment = record_payment(*args, "declined", "account_inactive")
    elif amount > account.payment_limit:
        payment = record_payment(*args, "declined", "payment_limit_exceeded")
    elif Decimal(spent_today) + amount > account.daily_limit:
        payment = record_payment(*args, "declined", "daily_limit_exceeded")
    elif amount > account.balance:
        payment = record_payment(*args, "declined", "insufficient_funds")
    else:
        payment = record_payment(*args, "approved", None)
        account.balance -= amount
        db.add(LedgerEntry(id=uid("ledger"), transaction_id=payment.id, account_id=account.id, amount=amount, balance_after=account.balance))
        reference = f"RCP-{uuid4().hex[:10].upper()}"
        document = {"reference": reference, "transaction_id": payment.id, "checkout_id": checkout.id, "merchant_id": checkout.merchant_id, "total": money(amount), "currency": checkout.currency}
        db.add(Receipt(id=uid("receipt"), transaction_id=payment.id, reference=reference, total_amount=amount, currency=checkout.currency, document_json=json.dumps(document, sort_keys=True)))
        mandate.status = "consumed"
    if payment.outcome != "approved" and mandate.status == "user_authorized":
        mandate.status = "used"
    audit(db, "mock-bank", "payment.authorization", payment.outcome, trace_id, {"reason": payment.reason, "amount": str(amount)}, payment.id)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(PaymentTransaction).where(PaymentTransaction.idempotency_key == idempotency_key))
        if existing and existing.request_hash == request_hash:
            return payment_view(db, existing, replayed=True)
        raise HTTPException(status_code=409, detail="Conflicting concurrent payment request")
    return payment_view(db, payment, replayed=False)


@app.post("/api/bank/authorize")
def authorize_payment(body: PaymentAuthorization, db: Session = Depends(get_db)):
    return authorize_payment_core(db, body.payment_mandate_id, body.account_id, body.idempotency_key)


def record_payment(db: Session, checkout: Checkout, mandate: Mandate, account: Account, key: str, request_hash: str, amount: Decimal, outcome: str, reason: str | None) -> PaymentTransaction:
    payment = PaymentTransaction(id=uid("payment"), checkout_id=checkout.id, mandate_id=mandate.id, account_id=account.id, idempotency_key=key, request_hash=request_hash, amount=amount, currency=checkout.currency, status="completed", outcome=outcome, reason=reason)
    db.add(payment)
    db.flush()
    return payment


def payment_view(db: Session, payment: PaymentTransaction, replayed: bool) -> dict:
    receipt = db.scalar(select(Receipt).where(Receipt.transaction_id == payment.id))
    return {"id": payment.id, "checkout_id": payment.checkout_id, "amount": as_float(payment.amount), "currency": payment.currency, "status": payment.status, "outcome": payment.outcome, "reason": payment.reason, "idempotency_key": payment.idempotency_key, "receipt_reference": receipt.reference if receipt else None, "replayed": replayed}


@app.get("/api/bank/transactions")
def list_transactions(db: Session = Depends(get_db)):
    return [payment_view(db, row, False) for row in db.scalars(select(PaymentTransaction).order_by(PaymentTransaction.created_at.desc())).all()]


@app.get("/api/bank/ledger")
def list_ledger(db: Session = Depends(get_db)):
    rows = db.scalars(select(LedgerEntry).order_by(LedgerEntry.created_at.desc())).all()
    return [{"id": row.id, "transaction_id": row.transaction_id, "account_id": row.account_id, "amount": as_float(row.amount), "type": row.entry_type, "balance_after": as_float(row.balance_after), "created_at": iso(row.created_at)} for row in rows]


# ===========================================================================
# Udeshika: Audit, monitoring and shared administration
# ===========================================================================
@app.post("/api/audit/events", status_code=202)
def submit_audit_event(body: AuditSubmission, db: Session = Depends(get_db)):
    if body.outcome not in {"success", "failure", "approved", "declined", "rejected", "pending"}:
        raise HTTPException(status_code=422, detail="A recognized outcome is required")
    audit(db, body.component, body.event_type, body.outcome, body.trace_id, body.details, body.transaction_id, actor_id=body.actor_id, session_id=body.session_id)
    db.commit()
    return {"accepted": True}


@app.get("/api/audit/events", dependencies=[Depends(require_auditor)])
def list_audit_events(
    trace_id: str | None = None, transaction_id: str | None = None, session_id: str | None = None, actor_id: str | None = None,
    component: str | None = None, outcome: str | None = None, limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db),
):
    stmt = select(AuditEvent)
    for column, value in ((AuditEvent.trace_id, trace_id), (AuditEvent.transaction_id, transaction_id), (AuditEvent.session_id, session_id), (AuditEvent.actor_id, actor_id), (AuditEvent.component, component), (AuditEvent.outcome, outcome)):
        if value:
            stmt = stmt.where(column == value)
    rows = db.scalars(stmt.order_by(AuditEvent.created_at.desc()).limit(limit)).all()
    return [{"id": row.id, "trace_id": row.trace_id, "transaction_id": row.transaction_id, "session_id": row.session_id, "actor_id": row.actor_id, "component": row.component, "event_type": row.event_type, "outcome": row.outcome, "details": json.loads(row.details_json), "created_at": iso(row.created_at)} for row in rows]


HEALTH_PROBES = {"shopping-agent": ShoppingSession, "merchant": Product, "secure-wallet": Mandate, "mock-bank": Account, "audit": AuditEvent}
OWNERS = {"shopping-agent": "Jayalath J.H.P.H.K.", "merchant": "Dahamsa WKMS", "secure-wallet": "Seneviratne MVTP", "audit": "Udeshika P S", "mock-bank": "Kamburawala K.K.D.S.V."}


def probe_component(db: Session, component: str) -> dict:
    """HealthMonitor: read each component's own store and report status, latency and check time."""
    started = time.perf_counter()
    try:
        db.scalar(select(func.count()).select_from(HEALTH_PROBES[component]))
        status = "healthy"
    except Exception:  # noqa: BLE001 - any storage failure means the component is unhealthy
        db.rollback()
        status = "unhealthy"
    return {"component": component, "status": status, "owner": OWNERS[component], "latency_ms": round((time.perf_counter() - started) * 1000, 2), "checked_at": now_utc().isoformat()}


@app.get("/api/health")
def all_health(db: Session = Depends(get_db)):
    return {name: probe_component(db, name) for name in COMPONENTS}


@app.get("/api/{component}/health")
def component_health(component: str, db: Session = Depends(get_db)):
    if component not in HEALTH_PROBES:
        raise HTTPException(status_code=404, detail="Unknown component")
    return probe_component(db, component)


@app.post("/api/admin/reset/{component}", dependencies=[Depends(require_admin)])
def reset_component(component: str, db: Session = Depends(get_db)):
    if component not in COMPONENTS:
        raise HTTPException(status_code=404, detail="Unknown component")
    if component == "audit":
        audit(db, "admin", "admin.audit.reset_refused", "rejected", uid("trace"), {"component": component, "reason": "append_only"}, actor_id="admin")
        db.commit()
        raise HTTPException(status_code=409, detail="Audit history is append-only and cannot be reset")
    # Demo entities form one referential chain. Resetting an upstream component
    # therefore clears the shared fixture transaction to avoid orphan evidence.
    clear_all_component_data(db)
    seed(db)
    cascaded = sorted(set(COMPONENTS) - {component, "audit"})
    audit(db, "admin", "admin.component.reset", "success", uid("trace"), {"component": component, "cascaded_components": cascaded}, actor_id="admin")
    db.commit()
    return {"component": component, "reset": True, "cascaded_components": cascaded}


@app.post("/api/admin/prepare/{component}", dependencies=[Depends(require_admin)])
def prepare_component_data(component: str, db: Session = Depends(get_db)):
    if component not in COMPONENTS:
        raise HTTPException(status_code=404, detail="Unknown component")
    seed(db)
    if component == "audit":
        audit(db, "audit", "demo.fixture.prepared", "success", uid("trace"), {"fixture": "audit-empty-timeline"}, actor_id="admin")
    audit(db, "admin", "admin.fixture.prepared", "success", uid("trace"), {"component": component}, actor_id="admin")
    db.commit()
    return {"component": component, "sample_data_ready": True}


@app.post("/api/admin/reset-all", dependencies=[Depends(require_admin)])
def reset_all(db: Session = Depends(get_db)):
    clear_all_component_data(db)
    seed(db)
    audit(db, "admin", "admin.reset_all", "success", uid("trace"), {"scenario": "A-happy-path-ready"}, actor_id="admin")
    db.commit()
    return {"reset": True, "scenario": "A-happy-path-ready"}


@app.post("/api/admin/scenarios/{code}", dependencies=[Depends(require_admin)])
def prepare_scenario(code: str, db: Session = Depends(get_db)):
    settings = {
        "A": (Decimal("500.00"), Decimal("250.00"), Decimal("1000.00"), 12, "Happy path"),
        "B": (Decimal("40.00"), Decimal("250.00"), Decimal("1000.00"), 12, "Insufficient funds"),
        "C": (Decimal("500.00"), Decimal("50.00"), Decimal("1000.00"), 12, "Payment limit exceeded"),
        "D": (Decimal("500.00"), Decimal("250.00"), Decimal("1000.00"), 0, "Out of stock"),
        "E": (Decimal("500.00"), Decimal("250.00"), Decimal("1000.00"), 12, "Idempotency replay"),
        "F": (Decimal("500.00"), Decimal("250.00"), Decimal("1000.00"), 12, "Conflicting idempotency request"),
        "G": (Decimal("500.00"), Decimal("250.00"), Decimal("50.00"), 12, "Daily limit exceeded"),
    }
    if code not in settings:
        raise HTTPException(status_code=404, detail="Scenario must be A–G")
    account = db.get(Account, "account-demo")
    product = db.get(Product, "product-sony")
    balance, limit, daily, stock, label = settings[code]
    account.balance, account.payment_limit, account.daily_limit, product.stock = balance, limit, daily, stock
    audit(db, "admin", "admin.scenario.prepared", "success", uid("trace"), {"scenario": code, "label": label}, actor_id="admin")
    db.commit()
    return {"scenario": code, "label": label, "prepared": True}
