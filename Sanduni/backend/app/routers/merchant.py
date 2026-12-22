"""Expose Merchant catalogue, checkout, and settlement operations over HTTP."""

import logging
from collections.abc import Callable
from decimal import Decimal
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy.orm import Session

from ..contracts import CartSelection, CheckoutCreation, CheckoutVerification, PaymentResult
from ..database import get_db, write_db
from ..errors import ServiceError
from ..schemas import CartCreate, OrderCompletion
from ..services import merchant_service as merchant
from ..services import shopping_service as shopping
from ..transport import bind_trace, error_body, error_response, service_access, trace_id

logger = logging.getLogger(__name__)
router = APIRouter()
READ_DB = Depends(get_db)
WRITE_DB = Depends(write_db)


def _http_error(error: ServiceError) -> HTTPException:
    """Log a rejected rule by code and translate it to the existing HTTP error."""
    logger.info("Merchant request rejected: %s", error.code)
    return HTTPException(error.status_code, detail=error_body(error.code, error.detail))


def _call_service[Result](operation: Callable[..., Result], *args, **kwargs) -> Result:
    """Call a service operation and translate its error for HTTP callers."""
    try:
        return operation(*args, **kwargs)
    except ServiceError as error:
        raise _http_error(error) from error


@router.get("/api/products", include_in_schema=False)
def list_products(q: str = "", max_price: Decimal | None = None, db: Session = READ_DB):
    """Filter active products by text and price, returning the legacy catalogue response."""
    return merchant.list_products(db, q, max_price)


@router.post("/api/merchant/carts", status_code=HTTPStatus.CREATED, include_in_schema=False)
def create_cart(body: CartCreate, db: Session = WRITE_DB):
    """Create a legacy cart from a selection, or return a missing-resource or stock/budget error."""
    return _call_service(merchant.create_cart, db, body.session_id, body.product_id, body.quantity)


@router.post("/api/merchant/checkouts/{cart_id}", status_code=HTTPStatus.CREATED, include_in_schema=False)
def create_checkout(cart_id: str, db: Session = READ_DB):
    """Return a signed legacy checkout for the cart, or a missing-cart or terms conflict."""
    return _call_service(merchant.create_checkout, db, cart_id)


@router.get("/api/merchant/checkouts")
def list_checkouts(db: Session = READ_DB):
    """Return legacy and current checkout summaries, newest first."""
    return merchant.list_checkouts(db)


@router.get("/api/merchant/orders")
def list_orders(db: Session = READ_DB):
    """Return completed Merchant orders from both checkout workflows, newest first."""
    return merchant.list_orders(db)


@router.post("/api/merchant/orders/complete", include_in_schema=False)
def complete_order(body: OrderCompletion, db: Session = READ_DB):
    """Complete the order for an approved legacy transaction or return a conflict."""
    return _call_service(merchant.complete_order, db, body.transaction_id)


@router.get("/api/merchant/products")
def products(
    q: Annotated[str, Query(max_length=merchant.MAX_CATALOGUE_QUERY_LENGTH)] = "",
    max_price: Annotated[Decimal | None, Query(gt=0)] = None,
    category: Annotated[str | None, Query(min_length=1, max_length=merchant.MAX_CATEGORY_LENGTH)] = None,
    limit: Annotated[int | None, Query(ge=1, le=merchant.MAX_CATALOGUE_PAGE_SIZE)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    db: Session = READ_DB,
):
    """Return the filtered catalogue page or a validation error for invalid query parameters."""
    return merchant.catalogue(
        db, q.casefold().split(), max_price, category=category, limit=limit, offset=offset
    )


@router.get("/api/merchant/categories")
def categories(db: Session = READ_DB):
    """Return labels and product counts for active catalogue categories."""
    return merchant.categories(db)


@router.put("/api/merchant/carts/{session_id}/items", dependencies=[service_access("shopping-agent")])
def update_cart_endpoint(session_id: str, body: CartSelection, request: Request, db: Session = WRITE_DB):
    """Apply a validated item selection or return the existing audited cart rejection."""
    session = _call_service(shopping.get_session, db, session_id, lock=True)
    bind_trace(request, session.trace_id)
    try:
        return merchant.update_cart(
            db, session_id, body.product_id, body.quantity, session.trace_id, session.budget
        )
    except merchant.MerchantError as error:
        logger.info("Merchant request rejected: %s", error.code)
        merchant.audit_cart_failure(db, error.code, session.trace_id, body.product_id)
        return error_response(error)


@router.post(
    "/api/merchant/checkouts", status_code=HTTPStatus.CREATED, dependencies=[service_access("shopping-agent")]
)
def create_snapshot_endpoint(
    body: CheckoutCreation, request: Request, response: Response, db: Session = WRITE_DB
):
    """Return a new or reused checkout for the cart, or the existing audited rejection."""
    session_id = _call_service(merchant.checkout_session_id, db, body.cart_id)
    session = _call_service(shopping.get_session, db, session_id, lock=True)
    bind_trace(request, session.trace_id)
    trace = trace_id(request)
    try:
        snapshot, created = merchant.create_snapshot(db, body.cart_id, trace)
    except merchant.MerchantError as error:
        logger.info("Merchant request rejected: %s", error.code)
        merchant.audit_checkout_failure(db, error.code, trace, body.cart_id)
        return error_response(error)
    if not created:
        response.status_code = HTTPStatus.OK
    return merchant.snapshot_payload(snapshot)


@router.post("/api/merchant/checkout-mandates/verify", dependencies=[service_access("shopping-agent")])
def verify_endpoint(body: CheckoutVerification, request: Request, db: Session = WRITE_DB):
    """Return the mandate decision, or an HTTP error for a missing checkout or mismatched trace."""
    trace = merchant.snapshot_trace(db, body.checkout_id)
    if trace is not None:
        bind_trace(request, trace)
    return _call_service(
        merchant.verification, db, body.checkout_id, body.checkout_mandate.model_dump(), trace_id(request)
    )


@router.post("/api/merchant/payment-results", dependencies=[service_access("secure-wallet")])
def settlement_endpoint(body: PaymentResult, request: Request, db: Session = WRITE_DB):
    """Settle the validated payment result or return the existing binding or replay conflict."""
    trace = merchant.snapshot_trace(db, body.checkout_id)
    if trace is not None:
        bind_trace(request, trace)
    return _call_service(merchant.settle_payment, db, body.model_dump(), trace_id(request))
