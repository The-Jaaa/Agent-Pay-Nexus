from datetime import timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..common import as_float, audit, checkout_view, iso, trace_for_checkout, uid
from ..database import get_db
from ..models import (
    ApprovalRequest,
    Cart,
    CartItem,
    Checkout,
    Order,
    PaymentTransaction,
    Product,
    SessionProgress,
    ShoppingSession,
    now_utc,
)
from ..schemas import CartCreate, OrderCompletion
from ..security import create_checkout_jwt, digest


router = APIRouter()


@router.get("/api/products")
def list_products(q: str = "", max_price: Decimal | None = None, db: Session = Depends(get_db)):
    stmt = select(Product).where(Product.active.is_(True))
    if q:
        stmt = stmt.where(or_(Product.name.ilike(f"%{q}%"), Product.description.ilike(f"%{q}%")))
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)
    rows = db.scalars(stmt.order_by(Product.price)).all()
    return [{"id": row.id, "name": row.name, "description": row.description, "price": as_float(row.price), "currency": row.currency, "stock": row.stock} for row in rows]


@router.post("/api/merchant/carts", status_code=201)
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


@router.post("/api/merchant/checkouts/{cart_id}", status_code=201)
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


@router.get("/api/merchant/checkouts")
def list_checkouts(db: Session = Depends(get_db)):
    return [checkout_view(db, row) for row in db.scalars(select(Checkout).order_by(Checkout.created_at.desc())).all()]


@router.get("/api/merchant/orders")
def list_orders(db: Session = Depends(get_db)):
    rows = db.scalars(select(Order).order_by(Order.completed_at.desc())).all()
    return [{"id": row.id, "checkout_id": row.checkout_id, "payment_transaction_id": row.payment_transaction_id, "status": row.status, "completed_at": iso(row.completed_at)} for row in rows]


@router.post("/api/merchant/orders/complete")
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
