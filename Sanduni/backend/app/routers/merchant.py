from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..common import as_float, audit, checkout_view, trace_for_checkout, uid
from ..contracts import CartSelection, CheckoutCreation, CheckoutVerification, PaymentResult, money, timestamp, utc
from ..database import get_db, write_db
from ..models import (
    ApprovalRequest,
    Cart,
    CartItem,
    Checkout,
    CheckoutSnapshot,
    MerchantSettlement,
    Order,
    PaymentTransaction,
    Product,
    SessionProgress,
    ShoppingSession,
    now_utc,
)
from ..observability import EVENTS
from ..schemas import CartCreate, OrderCompletion
from ..security import create_checkout_jwt, digest, verify_envelope
from ..transport import bind_trace, error_payload, fail, service_access, trace_id


router = APIRouter()
EVENTS["merchant"].add("checkout.withdrawn")


@router.get("/api/products", include_in_schema=False)
def list_products(q: str = "", max_price: Decimal | None = None, db: Session = Depends(get_db)):
    stmt = select(Product).where(Product.active.is_(True))
    if q:
        stmt = stmt.where(or_(Product.name.ilike(f"%{q}%"), Product.description.ilike(f"%{q}%")))
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)
    rows = db.scalars(stmt.order_by(Product.price)).all()
    return [{"id": row.id, "name": row.name, "description": row.description, "price": as_float(row.price), "currency": row.currency, "stock": row.stock} for row in rows]


@router.post("/api/merchant/carts", status_code=201, include_in_schema=False)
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


@router.post("/api/merchant/checkouts/{cart_id}", status_code=201, include_in_schema=False)
def create_checkout(cart_id: str, db: Session = Depends(get_db)):
    cart = db.get(Cart, cart_id, with_for_update=True)
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    if db.scalar(select(CheckoutSnapshot.id).where(CheckoutSnapshot.cart_id == cart_id).limit(1)):
        fail(409, "checkout_contract_in_use", "This cart uses the current checkout API")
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


@router.get("/api/merchant/checkouts")
def list_checkouts(db: Session = Depends(get_db)):
    snapshots = [(utc(row.created_at), snapshot_projection(row)) for row in db.scalars(select(CheckoutSnapshot))]
    for row in db.scalars(select(Checkout)):
        view = checkout_view(db, row)
        view.update(total=money(row.total), expires_at=timestamp(row.expires_at))
        snapshots.append((utc(row.created_at), view))
    return [view for _, view in sorted(snapshots, key=lambda item: item[0], reverse=True)]


@router.get("/api/merchant/orders")
def list_orders(db: Session = Depends(get_db)):
    views = [
        {"id": row.id, "checkout_id": row.checkout_id, "payment_transaction_id": row.payment_transaction_id,
         "status": row.status, "completed_at": timestamp(row.completed_at)}
        for row in db.scalars(select(Order))
    ]
    views.extend(
        {"id": row.order_id, "checkout_id": row.checkout_id, "payment_transaction_id": row.transaction_id,
         "status": row.status, "completed_at": timestamp(row.created_at)}
        for row in db.scalars(select(MerchantSettlement).where(MerchantSettlement.order_id.is_not(None)))
    )
    return sorted(views, key=lambda item: item["completed_at"], reverse=True)


@router.post("/api/merchant/orders/complete", include_in_schema=False)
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


def catalogue(db: Session, keywords: list[str], max_price: Decimal | None = None, *,
              category: str | None = None, limit: int | None = None, offset: int = 0) -> list[dict]:
    query = select(Product).where(Product.active.is_(True))
    for word in keywords:
        query = query.where(or_(
            Product.name.icontains(word, autoescape=True),
            Product.description.icontains(word, autoescape=True),
            Product.category.icontains(word, autoescape=True),
        ))
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if category is not None:
        query = query.where(Product.category == category)
    query = query.order_by(Product.price, Product.id).offset(offset).limit(limit)
    return [
        {"id": row.id, "name": row.name, "description": row.description,
         "price": money(row.price), "currency": row.currency, "stock": row.stock,
         "category": row.category, "image_url": row.image_url}
        for row in db.scalars(query)
    ]


@router.get("/api/merchant/products")
def products(q: str = Query("", max_length=500), max_price: Decimal | None = Query(None, gt=0),
             category: str | None = Query(None, min_length=1, max_length=60),
             limit: int | None = Query(None, ge=1, le=100), offset: int = Query(0, ge=0),
             db: Session = Depends(get_db)):
    return catalogue(db, q.casefold().split(), max_price, category=category, limit=limit, offset=offset)


@router.get("/api/merchant/categories")
def categories(db: Session = Depends(get_db)):
    rows = db.execute(select(Product.category, func.count(Product.id))
                      .where(Product.active.is_(True), Product.category.is_not(None))
                      .group_by(Product.category)).all()
    return sorted(
        ({"slug": slug, "label": slug.replace("-", " ").title(), "count": count} for slug, count in rows),
        key=lambda category: category["label"],
    )


def update_cart(db: Session, session_id: str, item: CartSelection, trace: str,
                budget: Decimal | None = None) -> dict:
    cart = db.scalar(select(Cart).where(Cart.session_id == session_id).with_for_update())
    if cart and cart.status == "ordered":
        fail(409, "cart_already_ordered", "Start a new session for another purchase")
    existing = {row.product_id: row for row in cart.items} if cart else {}
    product_ids = set(existing) | {item.product_id}
    products = {row.id: row for row in db.scalars(select(Product).where(Product.id.in_(product_ids))
                                                 .order_by(Product.id).with_for_update())}
    product = products.get(item.product_id)
    if not product or not product.active:
        fail(404, "product_not_found", "Active product not found")
    if product.stock < item.quantity:
        fail(409, "insufficient_stock", "Insufficient stock")
    if any(other.merchant_id != product.merchant_id or other.currency != product.currency for other in products.values()):
        fail(409, "mixed_merchant_cart", "A cart must contain items from one merchant and currency")
    total = product.price * item.quantity + sum(
        row.unit_price * row.quantity for product_id, row in existing.items() if product_id != item.product_id
    )
    if budget is not None and total > budget:
        fail(409, "over_budget", "Selected item exceeds the session budget")
    created = cart is None
    if created:
        cart = Cart(id=uid("cart"), session_id=session_id)
        db.add(cart)
    current = existing.get(item.product_id)
    if current is None or current.quantity != item.quantity or current.unit_price != product.price:
        if current is None:
            cart.items.append(CartItem(id=uid("item"), product_id=product.id, quantity=item.quantity, unit_price=product.price))
        else:
            current.quantity, current.unit_price = item.quantity, product.price
        cart.status = "active"
        for snapshot in db.scalars(select(CheckoutSnapshot).where(
            CheckoutSnapshot.cart_id == cart.id, CheckoutSnapshot.status.in_(("pending_approval", "verified"))
        )):
            snapshot.status = "superseded"
        audit(db, "merchant", "cart.created" if created else "cart.updated", "success", trace,
              {"cart_id": cart.id, "product_id": product.id, "quantity": item.quantity})
    cart.total = total
    db.flush()
    return {"cart_id": cart.id, "items": cart_items(cart), "total": money(total), "currency": "USD"}


def cart_items(cart: Cart) -> list[dict]:
    return [{"product_id": item.product_id, "quantity": item.quantity, "unit_price": money(item.unit_price)}
            for item in sorted(cart.items, key=lambda row: row.product_id)]


@router.put("/api/merchant/carts/{session_id}/items", dependencies=[service_access("shopping-agent")])
def update_cart_endpoint(session_id: str, body: CartSelection, request: Request, db: Session = Depends(write_db)):
    from .shopping import get_session

    session = get_session(db, session_id, lock=True)
    bind_trace(request, session.trace_id)
    try:
        return update_cart(db, session_id, body, session.trace_id, session.budget)
    except HTTPException as exc:
        return failed_cart_attempt(db, exc, session.trace_id, body.product_id)


def failed_cart_attempt(db: Session, exc: HTTPException, trace: str, product_id: str):
    payload = error_payload(exc)
    audit(db, "merchant", "cart.item.rejected", "failure", trace,
          {"product_id": product_id, "reason": payload["code"]})
    return JSONResponse(payload, status_code=exc.status_code)


def failed_checkout_attempt(db: Session, exc: HTTPException, trace: str, cart_id: str):
    payload = error_payload(exc)
    audit(db, "merchant", "checkout.creation", "failure", trace, {"cart_id": cart_id, "reason": payload["code"]})
    return JSONResponse(payload, status_code=exc.status_code)


def current_products(db: Session, items: list[dict]) -> list[Product] | None:
    products = [db.get(Product, item["product_id"], with_for_update=True) for item in items]
    if any(not product or not product.active or product.stock < item["quantity"]
           or money(product.price) != item["unit_price"] for product, item in zip(products, items)):
        return None
    return products


def snapshot_payload(snapshot: CheckoutSnapshot) -> dict:
    return {
        "checkout_id": snapshot.id, "total": money(snapshot.total), "currency": snapshot.currency,
        "checkout_hash": snapshot.checkout_hash, "checkout_jwt": snapshot.checkout_jwt,
        "expires_at": timestamp(snapshot.expires_at),
    }


def snapshot_projection(snapshot: CheckoutSnapshot) -> dict:
    return {
        "id": snapshot.id, "cart_id": snapshot.cart_id, "merchant_id": snapshot.merchant_id,
        "total": money(snapshot.total), "currency": snapshot.currency, "status": snapshot.status,
        "expires_at": timestamp(snapshot.expires_at), "checkout_hash": snapshot.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT",
        "approval_status": "approved" if snapshot.verified_mandate_id else None,
    }


def create_snapshot(db: Session, cart_id: str, trace: str, fresh: bool = False) -> tuple[CheckoutSnapshot, bool]:
    cart = db.get(Cart, cart_id, with_for_update=True)
    if not cart:
        fail(404, "cart_not_found", "Cart not found")
    if cart.status == "ordered":
        fail(409, "cart_already_ordered", "Cart has already been ordered")
    if db.scalar(select(Checkout.id).where(Checkout.cart_id == cart_id)):
        fail(409, "legacy_checkout_exists", "Start a new session to use the current checkout API")
    items = cart_items(cart)
    products = current_products(db, items)
    if not products:
        fail(409, "checkout_terms_changed", "Price or stock changed. Update the cart and request fresh review")
    prior = db.scalar(select(CheckoutSnapshot).where(CheckoutSnapshot.cart_id == cart_id)
                      .order_by(CheckoutSnapshot.created_at.desc(), CheckoutSnapshot.id).limit(1))
    if (not fresh and prior and prior.items == items and prior.status in {"pending_approval", "verified"}
            and utc(prior.expires_at) > now_utc() and prior.trace_id == trace):
        return prior, False
    if prior and prior.status in {"pending_approval", "verified"}:
        prior.status = "superseded"
    checkout_id = uid("checkout")
    expires = now_utc() + timedelta(minutes=10)
    claims = {
        "checkout_id": checkout_id, "merchant_id": products[0].merchant_id, "total": money(cart.total),
        "currency": "USD", "expires_at": timestamp(expires),
    }
    snapshot = CheckoutSnapshot(
        id=checkout_id, cart_id=cart_id, trace_id=trace, merchant_id=claims["merchant_id"], items=items,
        total=cart.total, checkout_hash=digest(claims), checkout_jwt=create_checkout_jwt(claims), expires_at=expires,
    )
    db.add(snapshot)
    cart.status = "checkout_created"
    db.flush()
    audit(db, "merchant", "checkout.jwt.created", "success", trace,
          {"checkout_id": checkout_id, "merchant_id": snapshot.merchant_id})
    return snapshot, True


@router.post("/api/merchant/checkouts", status_code=201, dependencies=[service_access("shopping-agent")])
def create_snapshot_endpoint(body: CheckoutCreation, request: Request, response: Response, db: Session = Depends(write_db)):
    from .shopping import get_session

    cart = db.get(Cart, body.cart_id)
    if not cart:
        fail(404, "cart_not_found", "Cart not found")
    bind_trace(request, get_session(db, cart.session_id, lock=True).trace_id)
    try:
        snapshot, created = create_snapshot(db, body.cart_id, trace_id(request))
    except HTTPException as exc:
        return failed_checkout_attempt(db, exc, trace_id(request), body.cart_id)
    if not created:
        response.status_code = 200
    return snapshot_payload(snapshot)


def locked_snapshot(db: Session, checkout_id: str) -> tuple[CheckoutSnapshot, Cart]:
    snapshot = db.get(CheckoutSnapshot, checkout_id)
    if not snapshot:
        fail(404, "checkout_not_found", "Checkout snapshot not found")
    cart = db.get(Cart, snapshot.cart_id, with_for_update=True)
    # Lock the cart before the snapshot, matching the order used by checkout creation.
    db.refresh(snapshot, with_for_update=True)
    return snapshot, cart


def review_terms_current(db: Session, checkout_id: str, trace: str) -> bool:
    snapshot, cart = locked_snapshot(db, checkout_id)
    return (
        snapshot.trace_id == trace and snapshot.status in {"pending_approval", "verified"}
        and utc(snapshot.expires_at) > now_utc() and cart_items(cart) == snapshot.items
        and current_products(db, snapshot.items) is not None
    )


def verification(db: Session, body: CheckoutVerification, trace: str) -> dict:
    snapshot, cart = locked_snapshot(db, body.checkout_id)
    mandate = body.checkout_mandate
    expected = {
        "checkout_id": snapshot.id, "checkout_hash": snapshot.checkout_hash,
        "total": money(snapshot.total), "currency": snapshot.currency,
        "decision": "approved", "expires_at": timestamp(snapshot.expires_at),
    }
    reason = None
    if trace != snapshot.trace_id:
        fail(409, "trace_mismatch", "Trace does not match this checkout")
    if not verify_envelope(mandate) or mandate.payload.model_dump() != expected:
        reason = "invalid_checkout_mandate"
    elif snapshot.status in {"verified", "completed", "payment_rejected"} and snapshot.verified_mandate_id == mandate.id:
        if snapshot.status == "verified" and (utc(snapshot.expires_at) <= now_utc() or cart_items(cart) != snapshot.items
                                                or current_products(db, snapshot.items) is None):
            reason = "checkout_terms_changed"
    elif snapshot.status != "pending_approval" or utc(snapshot.expires_at) <= now_utc() or cart_items(cart) != snapshot.items:
        reason = "checkout_terms_changed"
    elif current_products(db, snapshot.items) is None:
        reason = "checkout_terms_changed"
    else:
        snapshot.status = "verified"
        snapshot.verified_mandate_id = mandate.id
    result = "rejected" if reason else "accepted"
    audit(db, "merchant", "checkout.mandate.verified", "rejected" if reason else "success",
          trace, {"checkout_id": snapshot.id, "reason": reason})
    return {"result": result, **({"reason": reason} if reason else {})}


@router.post("/api/merchant/checkout-mandates/verify", dependencies=[service_access("shopping-agent")])
def verify_endpoint(body: CheckoutVerification, request: Request, db: Session = Depends(write_db)):
    snapshot = db.get(CheckoutSnapshot, body.checkout_id)
    if snapshot:
        bind_trace(request, snapshot.trace_id)
    return verification(db, body, trace_id(request))


def withdraw_checkout(db: Session, checkout_id: str, trace: str, reason: str | None) -> bool:
    try:
        snapshot, _ = locked_snapshot(db, checkout_id)
    except HTTPException as exc:
        if exc.status_code == 404:
            return False
        raise
    if snapshot.trace_id != trace or snapshot.status != "pending_approval" or utc(snapshot.expires_at) <= now_utc():
        return False
    snapshot.status = "rejected"
    audit(db, "merchant", "checkout.withdrawn", "rejected", trace,
          {"checkout_id": snapshot.id, "reason": reason or "shopper_rejected"})
    # Persist the transition within this transaction before a later lock refreshes the row.
    db.flush()
    return True


def settlement_view(row: MerchantSettlement, replayed: bool) -> dict:
    outcome = {"status": row.status, "replayed": replayed}
    if row.order_id:
        outcome["order_id"] = row.order_id
    if row.reason:
        outcome["reason"] = row.reason
    return outcome


def settle_payment(db: Session, result: PaymentResult, trace: str) -> dict:
    evidence_hash = digest(result.model_dump())
    prior = db.get(MerchantSettlement, result.transaction_id)
    if prior and prior.evidence_hash != evidence_hash:
        fail(409, "payment_evidence_conflict", "Transaction already has different payment evidence")
    snapshot, cart = locked_snapshot(db, result.checkout_id)
    if trace != snapshot.trace_id:
        fail(409, "trace_mismatch", "Trace does not match this checkout")
    prior = db.get(MerchantSettlement, result.transaction_id, populate_existing=True)
    if prior:
        if prior.evidence_hash != evidence_hash:
            fail(409, "payment_evidence_conflict", "Transaction already has different payment evidence")
        return settlement_view(prior, True)
    if (result.checkout_hash, result.amount, result.currency) != (
        snapshot.checkout_hash, money(snapshot.total), snapshot.currency
    ):
        fail(409, "payment_binding_mismatch", "Payment result does not match the checkout evidence")
    reason, products = result.reason, None
    if result.outcome == "approved":
        if snapshot.status != "verified" or not snapshot.verified_mandate_id or cart.status == "ordered":
            reason = "checkout_not_payable"
        elif cart_items(cart) != snapshot.items or (products := current_products(db, snapshot.items)) is None:
            reason = "checkout_terms_changed"
    order_id = None
    if result.outcome == "approved" and reason is None:
        for product, item in zip(products, snapshot.items):
            product.stock -= item["quantity"]
        order_id = uid("order")
        snapshot.status = "completed"
        cart.status = "ordered"
    elif snapshot.status == "verified":
        snapshot.status = "payment_rejected"
    row = MerchantSettlement(
        transaction_id=result.transaction_id, checkout_id=snapshot.id, evidence_hash=evidence_hash,
        status="completed" if order_id else "rejected", reason=reason, order_id=order_id,
    )
    db.add(row)
    audit(db, "merchant", "order.completed" if order_id else "order.completion",
          "success" if order_id else "failure", trace,
          {"checkout_id": snapshot.id, "order_id": order_id, "reason": reason}, result.transaction_id)
    return settlement_view(row, False)


@router.post("/api/merchant/payment-results", dependencies=[service_access("secure-wallet")])
def settlement_endpoint(body: PaymentResult, request: Request, db: Session = Depends(write_db)):
    snapshot = db.get(CheckoutSnapshot, body.checkout_id)
    if snapshot:
        bind_trace(request, snapshot.trace_id)
    return settle_payment(db, body, trace_id(request))
