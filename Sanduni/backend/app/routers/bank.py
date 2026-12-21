"""Expose Mock Bank HTTP endpoints and compatibility helpers for existing callers."""

import logging
from collections.abc import Callable
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..contracts import BankRequest
from ..database import get_db, write_db
from ..models import Account
from ..schemas import PaymentAuthorization
from ..services import bank_service as bank
from ..services.bank_service import daily_spent as daily_spent
from ..services.bank_service import payment_result as payment_result
from ..services.bank_service import payment_view as payment_view
from ..services.bank_service import record_payment as record_payment
from ..transport import error_body, error_payload, fail, permitted_caller, trace_id

logger = logging.getLogger(__name__)
router = APIRouter()
READ_DB = Depends(get_db)
WRITE_DB = Depends(write_db)
WALLET_CALLER = "secure-wallet"


def _call_service[Result](operation: Callable[..., Result], *args, **kwargs) -> Result:
    """Call a Bank operation or log its failure code and raise the existing HTTP error."""
    try:
        return operation(*args, **kwargs)
    except bank.BankError as error:
        logger.info("Mock Bank request rejected: %s", error.code)
        detail = error_body(error.code, error.detail)
        if error.code in (bank.LEGACY_NOT_FOUND, bank.LEGACY_CONFLICT):
            # Legacy callers also see the original plain HTTPException detail.
            detail = error.detail
        raise HTTPException(error.status_code, detail=detail) from error


def authorize(db: Session, body: BankRequest, trace: str) -> dict:
    """Authorize a Wallet request with its trace, returning the result or an HTTP error."""
    return _call_service(
        bank.authorize, db, body.account_id, body.payment_mandate.model_dump(), body.idempotency_key, trace
    )


def authorize_legacy(body: PaymentAuthorization, db: Session):
    """Authorize a legacy request, returning its result or the existing HTTP error."""
    return _call_service(
        bank.authorize_legacy, db, body.payment_mandate_id, body.account_id, body.idempotency_key
    )


def payment_reason(db: Session, body: BankRequest, account: Account) -> tuple[str, str | None]:
    """Evaluate a validated request for an account and return its outcome and reason."""
    return _call_service(bank.payment_reason, db, body.payment_mandate.model_dump(), account)


@router.get("/api/bank/accounts")
def list_accounts(db: Session = READ_DB):
    """Return the mock account summaries from the request's read session."""
    return bank.list_accounts(db)


@router.get("/api/bank/pending-mandates", include_in_schema=False)
def pending_payment_mandates(db: Session = READ_DB):
    """Return pending legacy payment mandates from the request's read session."""
    return bank.pending_payment_mandates(db)


@router.get("/api/bank/transactions")
def list_transactions(db: Session = READ_DB):
    """Return current and legacy payment decisions from the request's read session."""
    return bank.list_transactions(db)


@router.get("/api/bank/ledger")
def list_ledger(db: Session = READ_DB):
    """Return current and legacy debit records from the request's read session."""
    return bank.list_ledger(db)


@router.post("/api/bank/authorize")
def authorize_payment(body: BankRequest | PaymentAuthorization, request: Request, db: Session = WRITE_DB):
    """Authorize a Wallet mandate and return its result or the existing HTTP error."""
    if permitted_caller(request) != WALLET_CALLER:
        fail(
            HTTPStatus.FORBIDDEN,
            "forbidden_caller",
            "Only Secure Wallet may authorize a signed PaymentMandate",
        )
    try:
        if isinstance(body, BankRequest):
            return authorize(db, body, trace_id(request))
        return authorize_legacy(body, db)
    except HTTPException as error:
        payload = error_payload(error)
        # A conflicting retry stages only an audit event. Return the 409 and let it commit.
        if payload["code"] == bank.KEY_CONFLICT:
            return JSONResponse(payload, status_code=error.status_code)
        raise
