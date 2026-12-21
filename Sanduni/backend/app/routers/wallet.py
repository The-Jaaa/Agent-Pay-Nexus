"""Expose Wallet reviews, decisions, mandates and payment results over HTTP."""

from collections.abc import Callable
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..contracts import PaymentResult, ReviewCreation
from ..database import get_db, write_db
from ..models import ShoppingSession, WalletReview, now_utc
from ..schemas import ApprovalDecision, RejectionDecision
from ..services import wallet_service as wallet
from ..services.wallet_service import needs_fresh_review as needs_fresh_review
from ..transport import bind_trace, error_body, service_access, trace_id

router = APIRouter()
READ_DB = Depends(get_db)
WRITE_DB = Depends(write_db)


def _http_error(exc: wallet.WalletError) -> HTTPException:
    return HTTPException(exc.status_code, detail=error_body(exc.code, exc.detail), headers=exc.headers)


def _call_service[Result](operation: Callable[..., Result], *args, **kwargs) -> Result:
    try:
        return operation(*args, **kwargs)
    except wallet.WalletError as exc:
        raise _http_error(exc) from exc


def _bind_review(
    db: Session,
    review_id: str,
    request: Request,
) -> tuple[WalletReview | None, ShoppingSession | None]:
    review, shopping_session = _call_service(wallet.lock_review, db, review_id)
    if review is not None:
        bind_trace(request, review.trace_id)
    return review, shopping_session


def create_review(db: Session, body: ReviewCreation, trace: str, cart_id: str) -> tuple[WalletReview, bool]:
    """Create a review for existing Shopping callers or raise their usual HTTP error."""
    return _call_service(
        wallet.create_review,
        db,
        body.checkout_id,
        body.checkout_jwt,
        body.session_id,
        body.mandate_content.model_dump(),
        trace,
        cart_id,
    )


@router.get("/api/wallet/reviews")
def wallet_reviews(db: Session = READ_DB):
    """Return recent Wallet reviews, including pending and approved legacy checkouts."""
    return wallet.list_reviews(db)


@router.get("/api/wallet/mandates")
def list_mandates(db: Session = READ_DB):
    """Return the Wallet's legacy and current issued mandates, newest first."""
    return wallet.list_mandates(db)


@router.post(
    "/api/wallet/reviews", status_code=HTTPStatus.CREATED, dependencies=[service_access("shopping-agent")]
)
def review_endpoint(body: ReviewCreation, request: Request, db: Session = WRITE_DB):
    """Accept signed checkout terms and return a review ID or the existing evidence or conflict error."""
    shopping_session = _call_service(wallet.load_shopping_session, db, body.session_id)
    bind_trace(request, shopping_session.trace_id)
    return _call_service(
        wallet.open_review,
        db,
        shopping_session,
        body.checkout_id,
        body.checkout_jwt,
        body.mandate_content.model_dump(),
        trace_id(request),
    )


@router.post("/api/wallet/reviews/{id}/approve")
def approve_checkout(id: str, body: ApprovalDecision, request: Request, db: Session = WRITE_DB):
    """Approve a review with the supplied credential or return the existing decision error."""
    review, shopping_session = _bind_review(db, id, request)
    if review is None:
        return _call_service(wallet.approve_legacy, db, id, body.credential_id)
    try:
        return wallet.approve_review(db, review, shopping_session, body.credential_id, clock=now_utc)
    except wallet.WalletError as exc:
        if exc.code in {wallet.CHECKOUT_EXPIRED, wallet.CHECKOUT_TERMS_CHANGED}:
            # Return the conflict so the write session commits the recorded expiry or rejection.
            return JSONResponse(error_body(exc.code, exc.detail), status_code=exc.status_code)
        raise _http_error(exc) from exc


@router.post("/api/wallet/reviews/{id}/reject")
def reject_checkout(id: str, body: RejectionDecision, request: Request, db: Session = WRITE_DB):
    """Reject a review with the supplied reason or return a conflict for an approved review."""
    review, shopping_session = _bind_review(db, id, request)
    if review is None:
        return _call_service(wallet.reject_legacy, db, id, body.reason)
    return _call_service(wallet.reject_review, db, review, shopping_session, body.reason)


@router.post("/api/wallet/payment-results", dependencies=[service_access(wallet.WALLET_COMPONENT)])
def payment_result_endpoint(body: PaymentResult, request: Request, db: Session = WRITE_DB):
    """Forward validated Bank evidence and return the Merchant outcome or the existing binding error."""
    review, shopping_session = _call_service(wallet.lock_payment_review, db, body.checkout_id)
    bind_trace(request, review.trace_id)
    return _call_service(
        wallet.forward_result, db, review, shopping_session, body.model_dump(exclude_none=True)
    )
