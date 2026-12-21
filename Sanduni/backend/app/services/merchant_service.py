"""Apply Merchant catalogue, cart, checkout, and settlement rules in a database session."""

import logging
from datetime import timedelta
from decimal import Decimal
from http import HTTPStatus

from pydantic import ValidationError
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..common import as_float, audit, checkout_view, trace_for_checkout, uid
from ..constants import (
    DEFAULT_CURRENCY,
    MAX_QUANTITY,
    AuthorizationStatus,
    CheckoutStatus,
    OrderStatus,
    ReviewStatus,
    SessionStatus,
)
from ..contracts import PaymentResult, SignedCheckout, money, timestamp, utc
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
from ..security import create_checkout_jwt, digest, verify_envelope

logger = logging.getLogger(__name__)

MERCHANT_COMPONENT = "merchant"
CHECKOUT_TTL = timedelta(minutes=10)
MAX_CATALOGUE_QUERY_LENGTH = 500
MAX_CATEGORY_LENGTH = 60
MAX_CATALOGUE_PAGE_SIZE = 100
MIN_CART_QUANTITY = 1
CART_ACTIVE = "active"
CART_CHECKOUT_CREATED = "checkout_created"
CART_ORDERED = "ordered"
OPEN_SNAPSHOT_STATES = (CheckoutStatus.PENDING_APPROVAL, CheckoutStatus.VERIFIED)
VERIFIED_SNAPSHOT_STATES = (
    CheckoutStatus.VERIFIED,
    CheckoutStatus.COMPLETED,
    CheckoutStatus.PAYMENT_REJECTED,
)
MANDATE_ACCEPTED = "accepted"
MANDATE_REJECTED = "rejected"
AUDIT_SUCCESS = "success"
AUDIT_FAILURE = "failure"
AUDIT_REJECTED = "rejected"
CHECKOUT_WITHDRAWN_EVENT = "checkout.withdrawn"
CART_NOT_FOUND = "cart_not_found"
CHECKOUT_NOT_FOUND = "checkout_not_found"
CHECKOUT_TERMS_CHANGED = "checkout_terms_changed"
TRACE_MISMATCH = "trace_mismatch"
PAYMENT_EVIDENCE_CONFLICT = "payment_evidence_conflict"
INVALID_CHECKOUT_MANDATE = "invalid_checkout_mandate"
INVALID_INPUT = "invalid_input"
INVALID_INPUT_DETAIL = "Request does not match the API contract"
INSUFFICIENT_STOCK = "insufficient_stock"
OVER_BUDGET = "over_budget"
CART_ALREADY_ORDERED = "cart_already_ordered"

EVENTS[MERCHANT_COMPONENT].add(CHECKOUT_WITHDRAWN_EVENT)


class MerchantError(Exception):
    """Carry a Merchant rule's public code, message, and response status."""

    def __init__(self, status_code: int, code: str, detail: str) -> None:
        """Initialize the error from its status, code, and public detail."""
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail


def list_products(db: Session, query: str, max_price: Decimal | None) -> list[dict]:
    """Return active products matching legacy search text and an optional price cap."""
    statement = select(Product).where(Product.active.is_(True))
    if query:
        statement = statement.where(
            or_(Product.name.ilike(f"%{query}%"), Product.description.ilike(f"%{query}%"))
        )
    if max_price is not None:
        statement = statement.where(Product.price <= max_price)
    rows = db.scalars(statement.order_by(Product.price)).all()
    return [
        {
            "id": row.id,
            "name": row.name,
            "description": row.description,
            "price": as_float(row.price),
            "currency": row.currency,
            "stock": row.stock,
        }
        for row in rows
    ]


def create_cart(db: Session, session_id: str, product_id: str, quantity: int) -> dict:
    """Create and commit a legacy cart for a selection, or raise MerchantError if it cannot be added."""
    _validate_quantity(quantity)
    shopping = db.get(ShoppingSession, session_id, with_for_update=True)
    product = db.get(Product, product_id)
    if not shopping or not product or not product.active:
        raise MerchantError(HTTPStatus.NOT_FOUND, "not_found", "Session or product not found")
    if product.stock < quantity:
        audit(
            db,
            MERCHANT_COMPONENT,
            "cart.item.rejected",
            AUDIT_FAILURE,
            shopping.trace_id,
            {"reason": INSUFFICIENT_STOCK, "product_id": product_id},
        )
        db.commit()
        raise MerchantError(HTTPStatus.CONFLICT, "conflict", "Insufficient stock")
    total = product.price * quantity
    if total > shopping.budget:
        audit(
            db,
            MERCHANT_COMPONENT,
            "cart.item.rejected",
            AUDIT_FAILURE,
            shopping.trace_id,
            {"reason": OVER_BUDGET, "total": str(total)},
        )
        db.commit()
        raise MerchantError(HTTPStatus.CONFLICT, "conflict", "Selected item exceeds the session budget")
    if db.scalar(select(Cart.id).where(Cart.session_id == session_id)) is not None:
        raise MerchantError(HTTPStatus.CONFLICT, "conflict", "This session already has a cart")
    cart = Cart(id=uid("cart"), session_id=shopping.id, total=total)
    db.add(cart)
    db.add(
        CartItem(
            id=uid("item"),
            cart_id=cart.id,
            product_id=product.id,
            quantity=quantity,
            unit_price=product.price,
        )
    )
    shopping.status = SessionStatus.CART_READY.value
    db.add(
        SessionProgress(
            id=uid("progress"),
            session_id=shopping.id,
            step="cart_created",
            message=f"{product.name} added to the merchant cart",
        )
    )
    audit(
        db,
        MERCHANT_COMPONENT,
        "cart.created",
        AUDIT_SUCCESS,
        shopping.trace_id,
        {"cart_id": cart.id, "total": str(total)},
    )
    db.commit()
    return {
        "id": cart.id,
        "session_id": cart.session_id,
        "total": as_float(cart.total),
        "status": cart.status,
    }


def create_checkout(db: Session, cart_id: str) -> dict:
    """Return signed legacy checkout evidence for a cart or raise MerchantError if its terms changed."""
    cart = db.get(Cart, cart_id, with_for_update=True)
    if not cart:
        raise MerchantError(HTTPStatus.NOT_FOUND, "not_found", "Cart not found")
    if db.scalar(select(CheckoutSnapshot.id).where(CheckoutSnapshot.cart_id == cart_id).limit(1)):
        raise MerchantError(
            HTTPStatus.CONFLICT, "checkout_contract_in_use", "This cart uses the current checkout API"
        )
    existing = db.scalar(select(Checkout).where(Checkout.cart_id == cart_id))
    if existing:
        return checkout_view(db, existing)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id))
    product = db.get(Product, item.product_id) if item else None
    shopping = db.get(ShoppingSession, cart.session_id)
    if not item or not product or product.stock < item.quantity or item.unit_price != product.price:
        audit(
            db,
            MERCHANT_COMPONENT,
            "checkout.creation",
            AUDIT_FAILURE,
            shopping.trace_id,
            {"reason": "price_or_stock_changed"},
        )
        db.commit()
        raise MerchantError(HTTPStatus.CONFLICT, "conflict", "Price or stock changed; rebuild the cart")
    checkout_id = uid("checkout")
    expires = now_utc() + CHECKOUT_TTL
    # Sign the same legacy claims used to calculate the stored checkout hash.
    evidence = {
        "checkout_id": checkout_id,
        "merchant_id": product.merchant_id,
        "total": str(cart.total),
        "currency": DEFAULT_CURRENCY,
        "expires_at": expires.isoformat(),
    }
    checkout = Checkout(
        id=checkout_id,
        cart_id=cart.id,
        merchant_id=product.merchant_id,
        total=cart.total,
        currency=DEFAULT_CURRENCY,
        checkout_hash=digest(evidence),
        checkout_jwt=create_checkout_jwt(evidence),
        expires_at=expires,
    )
    db.add(checkout)
    db.add(ApprovalRequest(id=uid("approval"), checkout_id=checkout.id))
    cart.status = CART_CHECKOUT_CREATED
    shopping.status = SessionStatus.AWAITING_WALLET_APPROVAL.value
    db.add(
        SessionProgress(
            id=uid("progress"),
            session_id=shopping.id,
            step="wallet_handoff",
            message="Merchant-signed checkout evidence sent to the Secure Wallet",
        )
    )
    audit(
        db,
        MERCHANT_COMPONENT,
        "checkout.jwt.created",
        AUDIT_SUCCESS,
        shopping.trace_id,
        {"checkout_id": checkout.id, "merchant_id": checkout.merchant_id},
    )
    db.commit()
    return checkout_view(db, checkout)


def list_checkouts(db: Session) -> list[dict]:
    """Return checkout summaries from both workflows in descending creation order."""
    snapshots = [
        (utc(row.created_at), snapshot_projection(row)) for row in db.scalars(select(CheckoutSnapshot))
    ]
    for row in db.scalars(select(Checkout)):
        view = checkout_view(db, row)
        view.update(total=money(row.total), expires_at=timestamp(row.expires_at))
        snapshots.append((utc(row.created_at), view))
    return [view for _, view in sorted(snapshots, key=lambda item: item[0], reverse=True)]


def list_orders(db: Session) -> list[dict]:
    """Return completed legacy orders and current settlements in descending completion order."""
    views = [
        {
            "id": row.id,
            "checkout_id": row.checkout_id,
            "payment_transaction_id": row.payment_transaction_id,
            "status": row.status,
            "completed_at": timestamp(row.completed_at),
        }
        for row in db.scalars(select(Order))
    ]
    views.extend(
        {
            "id": row.order_id,
            "checkout_id": row.checkout_id,
            "payment_transaction_id": row.transaction_id,
            "status": row.status,
            "completed_at": timestamp(row.created_at),
        }
        for row in db.scalars(select(MerchantSettlement).where(MerchantSettlement.order_id.is_not(None)))
    )
    return sorted(views, key=lambda item: item["completed_at"], reverse=True)


def complete_order(db: Session, transaction_id: str) -> dict:
    """Complete or replay a legacy payment, raising MerchantError for invalid payment or stock."""
    payment = db.get(PaymentTransaction, transaction_id)
    if not payment or payment.outcome != AuthorizationStatus.APPROVED:
        raise MerchantError(
            HTTPStatus.CONFLICT, "conflict", "Only a validated approved payment can complete an order"
        )
    existing = db.scalar(select(Order).where(Order.payment_transaction_id == payment.id))
    if existing:
        return {"id": existing.id, "status": existing.status, "replayed": True}
    checkout = db.get(Checkout, payment.checkout_id)
    if checkout is None:
        raise MerchantError(
            HTTPStatus.CONFLICT, "conflict", "Only a validated approved payment can complete an order"
        )
    cart = db.get(Cart, checkout.cart_id)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id)) if cart else None
    product = db.get(Product, item.product_id) if item else None
    if not product or product.stock < item.quantity:
        audit(
            db,
            MERCHANT_COMPONENT,
            "order.completion",
            AUDIT_FAILURE,
            trace_for_checkout(db, checkout),
            {"reason": "stock_unavailable"},
            payment.id,
        )
        db.commit()
        raise MerchantError(HTTPStatus.CONFLICT, "conflict", "Stock unavailable")
    # An approved transaction decrements stock only when its order is first recorded.
    product.stock -= item.quantity
    order = Order(id=uid("order"), checkout_id=checkout.id, payment_transaction_id=payment.id)
    db.add(order)
    checkout.status = CheckoutStatus.COMPLETED.value
    cart.status = CART_ORDERED
    shopping = db.get(ShoppingSession, cart.session_id)
    shopping.status = SessionStatus.COMPLETED.value
    audit(
        db,
        MERCHANT_COMPONENT,
        "order.completed",
        AUDIT_SUCCESS,
        shopping.trace_id,
        {"order_id": order.id},
        payment.id,
    )
    db.commit()
    return {"id": order.id, "status": order.status, "replayed": False}


def catalogue(
    db: Session,
    keywords: list[str],
    max_price: Decimal | None = None,
    *,
    category: str | None = None,
    limit: int | None = None,
    offset: int = 0,
) -> list[dict]:
    """Return the price-ordered page of active products matching every keyword, category, and price cap."""
    query = select(Product).where(Product.active.is_(True))
    for word in keywords:
        query = query.where(
            or_(
                Product.name.icontains(word, autoescape=True),
                Product.description.icontains(word, autoescape=True),
                Product.category.icontains(word, autoescape=True),
            )
        )
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if category is not None:
        query = query.where(Product.category == category)
    query = query.order_by(Product.price, Product.id).offset(offset).limit(limit)
    return [
        {
            "id": row.id,
            "name": row.name,
            "description": row.description,
            "price": money(row.price),
            "currency": row.currency,
            "stock": row.stock,
            "category": row.category,
            "image_url": row.image_url,
        }
        for row in db.scalars(query)
    ]


def categories(db: Session) -> list[dict]:
    """Return active product counts by category, ordered by display label."""
    rows = db.execute(
        select(Product.category, func.count(Product.id))
        .where(Product.active.is_(True), Product.category.is_not(None))
        .group_by(Product.category)
    ).all()
    return sorted(
        ({"slug": slug, "label": slug.replace("-", " ").title(), "count": count} for slug, count in rows),
        key=lambda category: category["label"],
    )


def update_cart(
    db: Session, session_id: str, product_id: str, quantity: int, trace: str, budget: Decimal | None = None
) -> dict:
    """Set a cart line and return the new terms, or raise MerchantError for an invalid selection."""
    _validate_quantity(quantity)
    cart = db.scalar(select(Cart).where(Cart.session_id == session_id).with_for_update())
    if cart and cart.status == CART_ORDERED:
        raise MerchantError(
            HTTPStatus.CONFLICT, CART_ALREADY_ORDERED, "Start a new session for another purchase"
        )
    existing = {row.product_id: row for row in cart.items} if cart else {}
    # Lock the cart first, then products in ID order as in the checkout flow.
    product_ids = set(existing) | {product_id}
    products = {
        row.id: row
        for row in db.scalars(
            select(Product).where(Product.id.in_(product_ids)).order_by(Product.id).with_for_update()
        )
    }
    product = products.get(product_id)
    if not product or not product.active:
        raise MerchantError(HTTPStatus.NOT_FOUND, "product_not_found", "Active product not found")
    if product.stock < quantity:
        raise MerchantError(HTTPStatus.CONFLICT, INSUFFICIENT_STOCK, "Insufficient stock")
    if any(
        other.merchant_id != product.merchant_id or other.currency != product.currency
        for other in products.values()
    ):
        raise MerchantError(
            HTTPStatus.CONFLICT,
            "mixed_merchant_cart",
            "A cart must contain items from one merchant and currency",
        )
    total = product.price * quantity + sum(
        row.unit_price * row.quantity for existing_id, row in existing.items() if existing_id != product_id
    )
    if budget is not None and total > budget:
        raise MerchantError(HTTPStatus.CONFLICT, OVER_BUDGET, "Selected item exceeds the session budget")
    created = cart is None
    if created:
        cart = Cart(id=uid("cart"), session_id=session_id)
        db.add(cart)
    current = existing.get(product_id)
    if current is None or current.quantity != quantity or current.unit_price != product.price:
        if current is None:
            cart.items.append(
                CartItem(id=uid("item"), product_id=product.id, quantity=quantity, unit_price=product.price)
            )
        else:
            current.quantity, current.unit_price = quantity, product.price
        cart.status = CART_ACTIVE
        for snapshot in db.scalars(
            select(CheckoutSnapshot).where(
                CheckoutSnapshot.cart_id == cart.id, CheckoutSnapshot.status.in_(OPEN_SNAPSHOT_STATES)
            )
        ):
            snapshot.status = CheckoutStatus.SUPERSEDED.value
        audit(
            db,
            MERCHANT_COMPONENT,
            "cart.created" if created else "cart.updated",
            AUDIT_SUCCESS,
            trace,
            {"cart_id": cart.id, "product_id": product.id, "quantity": quantity},
        )
    cart.total = total
    db.flush()
    return {
        "cart_id": cart.id,
        "items": cart_items(cart),
        "total": money(total),
        "currency": DEFAULT_CURRENCY,
    }


def _validate_quantity(quantity: int) -> None:
    """Raise MerchantError when a cart quantity is outside the supported integer range."""
    if type(quantity) is not int or not MIN_CART_QUANTITY <= quantity <= MAX_QUANTITY:
        raise MerchantError(HTTPStatus.UNPROCESSABLE_ENTITY, INVALID_INPUT, INVALID_INPUT_DETAIL)


def cart_items(cart: Cart) -> list[dict]:
    """Project a cart into the product-ordered items stored in its checkout snapshot."""
    return [
        {"product_id": item.product_id, "quantity": item.quantity, "unit_price": money(item.unit_price)}
        for item in sorted(cart.items, key=lambda row: row.product_id)
    ]


def current_products(db: Session, items: list[dict]) -> list[Product] | None:
    """Lock products in item order and return them if every line still matches current price and stock."""
    products = [db.get(Product, item["product_id"], with_for_update=True) for item in items]
    if any(
        not product
        or not product.active
        or product.stock < item["quantity"]
        or money(product.price) != item["unit_price"]
        for product, item in zip(products, items, strict=True)
    ):
        return None
    return products


def snapshot_payload(snapshot: CheckoutSnapshot) -> dict:
    """Return the signed evidence and total for a checkout snapshot."""
    return {
        "checkout_id": snapshot.id,
        "total": money(snapshot.total),
        "currency": snapshot.currency,
        "checkout_hash": snapshot.checkout_hash,
        "checkout_jwt": snapshot.checkout_jwt,
        "expires_at": timestamp(snapshot.expires_at),
    }


def snapshot_projection(snapshot: CheckoutSnapshot) -> dict:
    """Return the checkout summary for the Merchant workspace."""
    return {
        "id": snapshot.id,
        "cart_id": snapshot.cart_id,
        "merchant_id": snapshot.merchant_id,
        "total": money(snapshot.total),
        "currency": snapshot.currency,
        "status": snapshot.status,
        "expires_at": timestamp(snapshot.expires_at),
        "checkout_hash": snapshot.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT",
        "approval_status": ReviewStatus.APPROVED.value if snapshot.verified_mandate_id else None,
    }


def create_snapshot(
    db: Session, cart_id: str, trace: str, fresh: bool = False
) -> tuple[CheckoutSnapshot, bool]:
    """Return a snapshot and its creation flag, or raise MerchantError for an ineligible cart."""
    cart = db.get(Cart, cart_id, with_for_update=True)
    if not cart:
        raise MerchantError(HTTPStatus.NOT_FOUND, CART_NOT_FOUND, "Cart not found")
    if cart.status == CART_ORDERED:
        raise MerchantError(HTTPStatus.CONFLICT, CART_ALREADY_ORDERED, "Cart has already been ordered")
    if db.scalar(select(Checkout.id).where(Checkout.cart_id == cart_id)):
        raise MerchantError(
            HTTPStatus.CONFLICT,
            "legacy_checkout_exists",
            "Start a new session to use the current checkout API",
        )
    items = cart_items(cart)
    products = current_products(db, items)
    if not products:
        raise MerchantError(
            HTTPStatus.CONFLICT,
            CHECKOUT_TERMS_CHANGED,
            "Price or stock changed. Update the cart and request fresh review",
        )
    prior = db.scalar(
        select(CheckoutSnapshot)
        .where(CheckoutSnapshot.cart_id == cart_id)
        .order_by(CheckoutSnapshot.created_at.desc(), CheckoutSnapshot.id)
        .limit(1)
    )
    # Reuse equally bound, unexpired evidence unless the caller needs a new review.
    if (
        not fresh
        and prior
        and prior.items == items
        and prior.status in OPEN_SNAPSHOT_STATES
        and utc(prior.expires_at) > now_utc()
        and prior.trace_id == trace
    ):
        return prior, False
    if prior and prior.status in OPEN_SNAPSHOT_STATES:
        prior.status = CheckoutStatus.SUPERSEDED.value
    checkout_id = uid("checkout")
    expires = now_utc() + CHECKOUT_TTL
    # Hash and sign the same checkout claims before persisting the immutable snapshot.
    claims = {
        "checkout_id": checkout_id,
        "merchant_id": products[0].merchant_id,
        "total": money(cart.total),
        "currency": DEFAULT_CURRENCY,
        "expires_at": timestamp(expires),
    }
    snapshot = CheckoutSnapshot(
        id=checkout_id,
        cart_id=cart_id,
        trace_id=trace,
        merchant_id=claims["merchant_id"],
        items=items,
        total=cart.total,
        checkout_hash=digest(claims),
        checkout_jwt=create_checkout_jwt(claims),
        expires_at=expires,
    )
    db.add(snapshot)
    cart.status = CART_CHECKOUT_CREATED
    db.flush()
    audit(
        db,
        MERCHANT_COMPONENT,
        "checkout.jwt.created",
        AUDIT_SUCCESS,
        trace,
        {"checkout_id": checkout_id, "merchant_id": snapshot.merchant_id},
    )
    return snapshot, True


def locked_snapshot(db: Session, checkout_id: str) -> tuple[CheckoutSnapshot, Cart]:
    """Return a locked snapshot and cart, or raise MerchantError if the checkout is missing."""
    snapshot = db.get(CheckoutSnapshot, checkout_id)
    if not snapshot:
        raise MerchantError(HTTPStatus.NOT_FOUND, CHECKOUT_NOT_FOUND, "Checkout snapshot not found")
    cart = db.get(Cart, snapshot.cart_id, with_for_update=True)
    # Lock the cart before the snapshot, matching the order used by checkout creation.
    db.refresh(snapshot, with_for_update=True)
    return snapshot, cart


def review_terms_current(db: Session, checkout_id: str, trace: str) -> bool:
    """Check whether the review still matches the cart, or raise MerchantError if the checkout is missing."""
    snapshot, cart = locked_snapshot(db, checkout_id)
    return (
        snapshot.trace_id == trace
        and snapshot.status in OPEN_SNAPSHOT_STATES
        and utc(snapshot.expires_at) > now_utc()
        and cart_items(cart) == snapshot.items
        and current_products(db, snapshot.items) is not None
    )


def verification(db: Session, checkout_id: str, checkout_mandate: dict, trace: str) -> dict:
    """Accept or reject signed terms for this checkout, raising MerchantError for invalid input or trace."""
    snapshot, cart = locked_snapshot(db, checkout_id)
    expected = {
        "checkout_id": snapshot.id,
        "checkout_hash": snapshot.checkout_hash,
        "total": money(snapshot.total),
        "currency": snapshot.currency,
        "decision": ReviewStatus.APPROVED.value,
        "expires_at": timestamp(snapshot.expires_at),
    }
    reason = None
    if trace != snapshot.trace_id:
        raise MerchantError(HTTPStatus.CONFLICT, TRACE_MISMATCH, "Trace does not match this checkout")
    try:
        mandate = SignedCheckout.model_validate(checkout_mandate)
        signature_is_valid = verify_envelope(mandate)
    except (ValidationError, UnicodeError) as error:
        logger.info("Merchant mandate rejected: %s", INVALID_INPUT)
        raise MerchantError(HTTPStatus.UNPROCESSABLE_ENTITY, INVALID_INPUT, INVALID_INPUT_DETAIL) from error
    # A valid signature must cover these exact terms. Only the same mandate can replay.
    if not signature_is_valid or mandate.payload.model_dump() != expected:
        reason = INVALID_CHECKOUT_MANDATE
    elif snapshot.status in VERIFIED_SNAPSHOT_STATES and snapshot.verified_mandate_id == mandate.id:
        if snapshot.status == CheckoutStatus.VERIFIED and (
            utc(snapshot.expires_at) <= now_utc()
            or cart_items(cart) != snapshot.items
            or current_products(db, snapshot.items) is None
        ):
            reason = CHECKOUT_TERMS_CHANGED
    elif (
        snapshot.status != CheckoutStatus.PENDING_APPROVAL
        or utc(snapshot.expires_at) <= now_utc()
        or cart_items(cart) != snapshot.items
    ) or current_products(db, snapshot.items) is None:
        reason = CHECKOUT_TERMS_CHANGED
    else:
        snapshot.status = CheckoutStatus.VERIFIED.value
        snapshot.verified_mandate_id = mandate.id
    decision = MANDATE_REJECTED if reason else MANDATE_ACCEPTED
    audit(
        db,
        MERCHANT_COMPONENT,
        "checkout.mandate.verified",
        AUDIT_REJECTED if reason else AUDIT_SUCCESS,
        trace,
        {"checkout_id": snapshot.id, "reason": reason},
    )
    return {"result": decision, "reason": reason} if reason else {"result": decision}


def withdraw_checkout(db: Session, checkout_id: str, trace: str, reason: str | None) -> bool:
    """Withdraw a matching, unexpired pending checkout and return whether it transitioned."""
    try:
        snapshot, _cart = locked_snapshot(db, checkout_id)
    except MerchantError as error:
        if error.code != CHECKOUT_NOT_FOUND:
            raise
        logger.debug("Merchant withdrawal skipped: %s", error.code)
        return False
    # A withdrawal cannot change an expired or already verified checkout.
    if (
        snapshot.trace_id != trace
        or snapshot.status != CheckoutStatus.PENDING_APPROVAL
        or utc(snapshot.expires_at) <= now_utc()
    ):
        return False
    snapshot.status = CheckoutStatus.REJECTED.value
    audit(
        db,
        MERCHANT_COMPONENT,
        CHECKOUT_WITHDRAWN_EVENT,
        AUDIT_REJECTED,
        trace,
        {"checkout_id": snapshot.id, "reason": reason or "shopper_rejected"},
    )
    # Persist the transition within this transaction before a later lock refreshes the row.
    db.flush()
    return True


def settlement_view(row: MerchantSettlement, replayed: bool) -> dict:
    """Return the recorded settlement status and any order ID or rejection reason."""
    outcome = {"status": row.status, "replayed": replayed}
    if row.order_id:
        outcome["order_id"] = row.order_id
    if row.reason:
        outcome["reason"] = row.reason
    return outcome


def settle_payment(db: Session, evidence: dict, trace: str) -> dict:
    """Record or replay payment evidence, raising MerchantError for missing checkout or conflicts."""
    try:
        payment = PaymentResult.model_validate(evidence)
    except ValidationError as error:
        logger.info("Merchant payment result rejected: %s", INVALID_INPUT)
        raise MerchantError(HTTPStatus.UNPROCESSABLE_ENTITY, INVALID_INPUT, INVALID_INPUT_DETAIL) from error
    transaction_id = payment.transaction_id
    evidence_hash = digest(payment.model_dump())
    prior = db.get(MerchantSettlement, transaction_id)
    if prior and prior.evidence_hash != evidence_hash:
        raise MerchantError(
            HTTPStatus.CONFLICT,
            PAYMENT_EVIDENCE_CONFLICT,
            "Transaction already has different payment evidence",
        )
    snapshot, cart = locked_snapshot(db, payment.checkout_id)
    if trace != snapshot.trace_id:
        raise MerchantError(HTTPStatus.CONFLICT, TRACE_MISMATCH, "Trace does not match this checkout")
    # Check again after locking the cart and snapshot so retries cannot decrement stock twice.
    prior = db.get(MerchantSettlement, transaction_id, populate_existing=True)
    if prior:
        if prior.evidence_hash != evidence_hash:
            raise MerchantError(
                HTTPStatus.CONFLICT,
                PAYMENT_EVIDENCE_CONFLICT,
                "Transaction already has different payment evidence",
            )
        return settlement_view(prior, True)
    if (payment.checkout_hash, payment.amount, payment.currency) != (
        snapshot.checkout_hash,
        money(snapshot.total),
        snapshot.currency,
    ):
        raise MerchantError(
            HTTPStatus.CONFLICT,
            "payment_binding_mismatch",
            "Payment result does not match the checkout evidence",
        )
    reason, products = payment.reason, None
    if payment.outcome == AuthorizationStatus.APPROVED:
        if (
            snapshot.status != CheckoutStatus.VERIFIED
            or not snapshot.verified_mandate_id
            or cart.status == CART_ORDERED
        ):
            reason = "checkout_not_payable"
        elif cart_items(cart) != snapshot.items or (products := current_products(db, snapshot.items)) is None:
            reason = CHECKOUT_TERMS_CHANGED
    order_id = None
    if payment.outcome == AuthorizationStatus.APPROVED and reason is None:
        # Stock is consumed only after successful payment and revalidation of the locked products.
        for product, item in zip(products, snapshot.items, strict=True):
            product.stock -= item["quantity"]
        order_id = uid("order")
        snapshot.status = CheckoutStatus.COMPLETED.value
        cart.status = CART_ORDERED
    elif snapshot.status == CheckoutStatus.VERIFIED:
        snapshot.status = CheckoutStatus.PAYMENT_REJECTED.value
    row = MerchantSettlement(
        transaction_id=transaction_id,
        checkout_id=snapshot.id,
        evidence_hash=evidence_hash,
        status=OrderStatus.COMPLETED.value if order_id else OrderStatus.REJECTED.value,
        reason=reason,
        order_id=order_id,
    )
    db.add(row)
    audit(
        db,
        MERCHANT_COMPONENT,
        "order.completed" if order_id else "order.completion",
        AUDIT_SUCCESS if order_id else AUDIT_FAILURE,
        trace,
        {"checkout_id": snapshot.id, "order_id": order_id, "reason": reason},
        transaction_id,
    )
    return settlement_view(row, False)


def audit_cart_failure(db: Session, code: str, trace: str, product_id: str) -> None:
    """Record the rule code for a rejected cart selection in the caller's transaction."""
    audit(
        db,
        MERCHANT_COMPONENT,
        "cart.item.rejected",
        AUDIT_FAILURE,
        trace,
        {"product_id": product_id, "reason": code},
    )


def audit_checkout_failure(db: Session, code: str, trace: str, cart_id: str) -> None:
    """Record the rule code for a failed checkout in the caller's transaction."""
    audit(
        db,
        MERCHANT_COMPONENT,
        "checkout.creation",
        AUDIT_FAILURE,
        trace,
        {"cart_id": cart_id, "reason": code},
    )


def checkout_session_id(db: Session, cart_id: str) -> str:
    """Return the cart's session ID for trace binding, or raise MerchantError if the cart is missing."""
    cart = db.get(Cart, cart_id)
    if cart is None:
        raise MerchantError(HTTPStatus.NOT_FOUND, CART_NOT_FOUND, "Cart not found")
    return cart.session_id


def snapshot_trace(db: Session, checkout_id: str) -> str | None:
    """Read the checkout's trace for request correlation, if the snapshot exists."""
    snapshot = db.get(CheckoutSnapshot, checkout_id)
    return snapshot.trace_id if snapshot is not None else None
