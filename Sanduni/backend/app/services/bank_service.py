"""Implement Mock Bank payment rules, idempotency, ledger reads, and legacy payments."""

import json
from datetime import UTC, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
from http import HTTPStatus
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..common import as_float, audit, mandate_view, trace_for_checkout, uid
from ..constants import DEFAULT_CURRENCY, AccountStatus, AuthorizationStatus, MandateType
from ..contracts import SignedPayment, money, timestamp
from ..models import (
    Account,
    BankAuthorization,
    Checkout,
    LedgerEntry,
    Mandate,
    PaymentTransaction,
    Receipt,
    Signature,
    now_utc,
)
from ..security import digest, verify_envelope, verify_signature

AUDIT_COMPONENT = "mock-bank"
AUDIT_KEY_CONFLICT = "payment.idempotency_conflict"
AUDIT_REPLAY = "payment.result.replayed"
AUDIT_AUTHORIZATION = "payment.authorization"
AUDIT_FAILURE = "failure"
USER_AUTHORIZED = "user_authorized"
MANDATE_CONSUMED = "consumed"
PAYMENT_COMPLETED = "completed"
LEDGER_DEBIT = "debit"
RECEIPT_SUFFIX_LENGTH = 10
UTC_DAY = timedelta(days=1)
ZERO_AMOUNT = Decimal(0)
KEY_CONFLICT = "idempotency_conflict"
LEGACY_NOT_FOUND = "not_found"
LEGACY_CONFLICT = "conflict"
INVALID_MANDATE = "invalid_mandate"
MANDATE_EXPIRED = "mandate_expired"
MANDATE_ALREADY_USED = "mandate_already_used"
ACCOUNT_INACTIVE = "account_inactive"
PAYMENT_LIMIT_EXCEEDED = "payment_limit_exceeded"
DAILY_LIMIT_EXCEEDED = "daily_limit_exceeded"
INSUFFICIENT_FUNDS = "insufficient_funds"


class BankError(Exception):
    """Carry an expected Bank failure code, detail, and response status to the router."""

    def __init__(self, status_code: int, code: str, detail: str):
        """Store the status, stable code, and display text for this failure."""
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail


def list_accounts(db: Session):
    """Read the session's accounts and return the existing balance and limit fields."""
    rows = db.scalars(select(Account)).all()
    return [
        {
            "id": row.id,
            "owner_id": row.owner_id,
            "masked_number": row.masked_number,
            "balance": money(row.balance),
            "limit": money(row.payment_limit),
            "daily_limit": money(row.daily_limit),
            "currency": row.currency,
            "status": row.status,
        }
        for row in rows
    ]


def pending_payment_mandates(db: Session):
    """Read pending payment mandates in newest-first order and return their views."""
    rows = db.scalars(
        select(Mandate)
        .where(Mandate.mandate_type == MandateType.PAYMENT.value, Mandate.status == USER_AUTHORIZED)
        .order_by(Mandate.created_at.desc())
    ).all()
    return [mandate_view(db, row) for row in rows]


def record_payment(
    db: Session,
    checkout: Checkout,
    mandate: Mandate,
    account: Account,
    key: str,
    request_hash: str,
    amount: Decimal,
    outcome: str,
    reason: str | None,
) -> PaymentTransaction:
    """Stage a legacy payment with its request hash and outcome, returning the flushed row."""
    payment = PaymentTransaction(
        id=uid("payment"),
        checkout_id=checkout.id,
        mandate_id=mandate.id,
        account_id=account.id,
        idempotency_key=key,
        request_hash=request_hash,
        amount=amount,
        status=PAYMENT_COMPLETED,
        outcome=outcome,
        reason=reason,
    )
    db.add(payment)
    db.flush()
    return payment


def payment_view(db: Session, payment: PaymentTransaction, replayed: bool) -> dict:
    """Return a legacy payment projection with its receipt and the supplied replay flag."""
    receipt = db.scalar(select(Receipt).where(Receipt.transaction_id == payment.id))
    return {
        "id": payment.id,
        "checkout_id": payment.checkout_id,
        "amount": as_float(payment.amount),
        "status": payment.status,
        "outcome": payment.outcome,
        "reason": payment.reason,
        "idempotency_key": payment.idempotency_key,
        "receipt_reference": receipt.reference if receipt else None,
        "replayed": replayed,
    }


def list_transactions(db: Session):
    """Return current and legacy payment decisions sorted by creation time."""
    legacy = [
        (
            timestamp(row.created_at),
            payment_view(db, row, False) | {"amount": money(row.amount), "currency": DEFAULT_CURRENCY},
        )
        for row in db.scalars(select(PaymentTransaction))
    ]
    current = [
        (
            timestamp(row.created_at),
            {
                "id": row.id,
                "checkout_id": row.checkout_id,
                "amount": money(row.amount),
                "currency": row.currency,
                "status": PAYMENT_COMPLETED,
                "outcome": row.outcome,
                "reason": row.reason,
                "idempotency_key": row.idempotency_key,
                "receipt_reference": row.receipt_reference,
                "replayed": False,
            },
        )
        for row in db.scalars(select(BankAuthorization))
    ]
    return [value for _, value in sorted(legacy + current, key=lambda entry: entry[0], reverse=True)]


def list_ledger(db: Session):
    """Return recorded current and legacy debits sorted by creation time."""
    rows = [
        {
            "id": row.id,
            "transaction_id": row.transaction_id,
            "account_id": row.account_id,
            "amount": money(row.amount),
            "currency": DEFAULT_CURRENCY,
            "type": row.entry_type,
            "balance_after": money(row.balance_after),
            "created_at": timestamp(row.created_at),
        }
        for row in db.scalars(select(LedgerEntry))
    ]
    rows.extend(
        {
            "id": row.ledger_id,
            "transaction_id": row.id,
            "account_id": row.account_id,
            "amount": money(row.amount),
            "currency": row.currency,
            "type": LEDGER_DEBIT,
            "balance_after": money(row.balance_after),
            "created_at": timestamp(row.created_at),
        }
        for row in db.scalars(select(BankAuthorization).where(BankAuthorization.ledger_id.is_not(None)))
    )
    return sorted(rows, key=lambda row: row["created_at"], reverse=True)


def daily_spent(db: Session, account_id: str) -> Decimal:
    # Debit totals use the half-open UTC calendar day, regardless of local time.
    """Sum an account's approved debits for the current UTC day using Decimal amounts."""
    start = datetime.combine(now_utc().date(), time.min, tzinfo=UTC)
    end = start + UTC_DAY
    total = ZERO_AMOUNT
    for table, approved in (
        (BankAuthorization, BankAuthorization.outcome == AuthorizationStatus.APPROVED.value),
        (LedgerEntry, LedgerEntry.entry_type == LEDGER_DEBIT),
    ):
        total += db.scalar(
            select(func.coalesce(func.sum(table.amount), ZERO_AMOUNT)).where(
                table.account_id == account_id,
                table.created_at >= start,
                table.created_at < end,
                approved,
            )
        )
    return total


def payment_result(row: BankAuthorization, replayed: bool) -> dict:
    """Return the current authorization result and include optional evidence when present."""
    result = {
        "transaction_id": row.id,
        "checkout_id": row.checkout_id,
        "checkout_hash": row.checkout_hash,
        "amount": money(row.amount),
        "currency": row.currency,
        "outcome": row.outcome,
        "replayed": replayed,
    }
    if row.reason:
        result["reason"] = row.reason
    if row.receipt_reference:
        result["receipt_reference"] = row.receipt_reference
    return result


def _account_reason(db: Session, account: Account, amount: Decimal) -> tuple[str, str | None]:
    """Return the first account or amount decline, or the approved outcome."""
    if account.status != AccountStatus.ACTIVE:
        return AuthorizationStatus.DECLINED.value, ACCOUNT_INACTIVE
    if amount > account.payment_limit:
        return AuthorizationStatus.DECLINED.value, PAYMENT_LIMIT_EXCEEDED
    if daily_spent(db, account.id) + amount > account.daily_limit:
        return AuthorizationStatus.DECLINED.value, DAILY_LIMIT_EXCEEDED
    if amount > account.balance:
        return AuthorizationStatus.DECLINED.value, INSUFFICIENT_FUNDS
    return AuthorizationStatus.APPROVED.value, None


def _signed_payment(evidence: dict) -> SignedPayment:
    """Validate the plain signed-payment evidence or raise a Bank input error."""
    try:
        return SignedPayment.model_validate(evidence)
    except ValidationError as error:
        raise BankError(
            HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_input", "Request does not match the API contract"
        ) from error


def payment_reason(db: Session, evidence: dict, account: Account) -> tuple[str, str | None]:
    """Return the first failed check for payment evidence, or raise on malformed input."""
    return _payment_reason(db, _signed_payment(evidence), account)


def _payment_reason(db: Session, mandate: SignedPayment, account: Account) -> tuple[str, str | None]:
    """Check evidence and single use before evaluating the supplied account's limits."""
    payload = mandate.payload
    amount = Decimal(payload.amount)
    try:
        expires = datetime.fromisoformat(payload.expires_at)
    except ValueError:
        return AuthorizationStatus.REJECTED.value, INVALID_MANDATE
    # First check signed evidence and expiry, then single use. Account state,
    # per-payment limit, daily UTC limit, and balance follow in that order.
    if (
        not verify_envelope(mandate)
        or amount <= ZERO_AMOUNT
        or payload.account_id != account.id
        or payload.currency != account.currency
        or expires.tzinfo is None
    ):
        return AuthorizationStatus.REJECTED.value, INVALID_MANDATE
    if expires <= now_utc():
        return AuthorizationStatus.REJECTED.value, MANDATE_EXPIRED
    if mandate.id == payload.checkout_mandate_id or db.scalar(
        select(BankAuthorization.id).where(
            or_(
                BankAuthorization.approved_mandate_id == mandate.id,
                BankAuthorization.approved_checkout_id == payload.checkout_id,
            )
        )
    ):
        return AuthorizationStatus.REJECTED.value, MANDATE_ALREADY_USED
    return _account_reason(db, account, amount)


def authorize(db: Session, account_id: str, evidence: dict, idempotency_key: str, trace: str) -> dict:
    """Authorize the supplied evidence and return its stored result, or raise a BankError."""
    account = db.get(Account, account_id, with_for_update=True)
    if account is None:
        raise BankError(HTTPStatus.NOT_FOUND, "account_not_found", "Account not found")
    mandate = _signed_payment(evidence)
    payload = mandate.payload
    evidence_hash = digest({"account_id": account.id, "payment_mandate": mandate.model_dump()})
    prior = db.scalar(select(BankAuthorization).where(BankAuthorization.idempotency_key == idempotency_key))
    legacy_key = db.scalar(
        select(PaymentTransaction.id).where(PaymentTransaction.idempotency_key == idempotency_key)
    )
    # An identical key, evidence, and trace replay. A key bound to other evidence conflicts.
    if legacy_key or (prior and (prior.request_hash != evidence_hash or prior.trace_id != trace)):
        audit(
            db,
            AUDIT_COMPONENT,
            AUDIT_KEY_CONFLICT,
            AUDIT_FAILURE,
            trace,
            transaction_id=prior.id if prior else legacy_key,
        )
        raise BankError(
            HTTPStatus.CONFLICT, KEY_CONFLICT, "Idempotency key already belongs to a different request"
        )
    if prior:
        audit(db, AUDIT_COMPONENT, AUDIT_REPLAY, prior.outcome, trace, transaction_id=prior.id)
        return payment_result(prior, True)
    outcome, reason = _payment_reason(db, mandate, account)
    # Money remains Decimal through the Numeric columns and balance arithmetic.
    amount = Decimal(payload.amount)
    row = BankAuthorization(
        id=uid("payment"),
        checkout_id=payload.checkout_id,
        checkout_hash=payload.checkout_hash,
        mandate_id=mandate.id,
        account_id=account.id,
        trace_id=trace,
        idempotency_key=idempotency_key,
        request_hash=evidence_hash,
        amount=amount,
        currency=payload.currency,
        outcome=outcome,
        reason=reason,
    )
    if outcome == AuthorizationStatus.APPROVED.value:
        account.balance -= amount
        row.balance_after = account.balance
        row.ledger_id = uid("ledger")
        row.receipt_reference = f"RCP-{uuid4().hex[:RECEIPT_SUFFIX_LENGTH].upper()}"
        row.approved_checkout_id, row.approved_mandate_id = payload.checkout_id, mandate.id
    db.add(row)
    db.flush()
    audit(
        db,
        AUDIT_COMPONENT,
        AUDIT_AUTHORIZATION,
        outcome,
        trace,
        {"amount": payload.amount, "reason": reason},
        row.id,
    )
    return payment_result(row, False)


def authorize_legacy(db: Session, mandate_id: str, account_id: str, idempotency_key: str):
    """Authorize a stored legacy mandate or raise its existing BankError on lookup or conflict."""
    mandate = db.get(Mandate, mandate_id)
    account = db.get(Account, account_id, with_for_update=True)
    if not mandate or mandate.mandate_type != MandateType.PAYMENT.value or not account:
        raise BankError(HTTPStatus.NOT_FOUND, LEGACY_NOT_FOUND, "Payment mandate or account not found")
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    checkout = db.get(Checkout, mandate.checkout_id)
    if checkout is None:
        raise BankError(HTTPStatus.NOT_FOUND, LEGACY_NOT_FOUND, "Payment mandate or account not found")
    try:
        payload = json.loads(mandate.payload_json)
        amount = Decimal(payload["amount"])
    except (ValueError, TypeError, KeyError, InvalidOperation) as error:
        raise BankError(
            HTTPStatus.UNPROCESSABLE_ENTITY, INVALID_MANDATE, "Invalid payment mandate"
        ) from error
    if not amount.is_finite():
        raise BankError(HTTPStatus.UNPROCESSABLE_ENTITY, INVALID_MANDATE, "Invalid payment mandate")
    trace = trace_for_checkout(db, checkout)
    if db.scalar(select(BankAuthorization.id).where(BankAuthorization.idempotency_key == idempotency_key)):
        audit(db, AUDIT_COMPONENT, AUDIT_KEY_CONFLICT, AUDIT_FAILURE, trace)
        raise BankError(
            HTTPStatus.CONFLICT, KEY_CONFLICT, "Idempotency key already belongs to a different request"
        )
    request_payload = {
        "payment_mandate_id": mandate.id,
        "account_id": account.id,
        "amount": payload["amount"],
        "checkout_id": checkout.id,
    }
    request_hash = digest(request_payload)
    existing = db.scalar(
        select(PaymentTransaction).where(PaymentTransaction.idempotency_key == idempotency_key)
    )
    # Legacy replay uses its original request hash and preserves the original commit points.
    if existing:
        if existing.request_hash != request_hash:
            audit(
                db,
                AUDIT_COMPONENT,
                AUDIT_KEY_CONFLICT,
                AUDIT_FAILURE,
                trace,
                {"idempotency_key": idempotency_key},
                existing.id,
            )
            db.commit()
            raise BankError(
                HTTPStatus.CONFLICT,
                LEGACY_CONFLICT,
                "Idempotency key was already used for a different request",
            )
        audit(
            db,
            AUDIT_COMPONENT,
            AUDIT_REPLAY,
            existing.outcome,
            trace,
            {"idempotency_key": idempotency_key},
            existing.id,
        )
        db.commit()
        return payment_view(db, existing, replayed=True)
    if not signature or not verify_signature(payload, signature.value) or mandate.status != USER_AUTHORIZED:
        outcome, reason = AuthorizationStatus.REJECTED.value, INVALID_MANDATE
    else:
        outcome, reason = _account_reason(db, account, amount)
    payment = record_payment(
        db, checkout, mandate, account, idempotency_key, request_hash, amount, outcome, reason
    )
    if outcome == AuthorizationStatus.APPROVED.value:
        account.balance -= amount
        db.add(
            LedgerEntry(
                id=uid("ledger"),
                transaction_id=payment.id,
                account_id=account.id,
                amount=amount,
                balance_after=account.balance,
            )
        )
        db.add(
            Receipt(
                id=uid("receipt"),
                transaction_id=payment.id,
                reference=f"RCP-{uuid4().hex[:RECEIPT_SUFFIX_LENGTH].upper()}",
            )
        )
        mandate.status = MANDATE_CONSUMED
    audit(
        db,
        AUDIT_COMPONENT,
        AUDIT_AUTHORIZATION,
        payment.outcome,
        trace,
        {"reason": payment.reason, "amount": str(amount)},
        payment.id,
    )
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        existing = db.scalar(
            select(PaymentTransaction).where(PaymentTransaction.idempotency_key == idempotency_key)
        )
        if existing and existing.request_hash == request_hash:
            return payment_view(db, existing, replayed=True)
        raise BankError(
            HTTPStatus.CONFLICT, LEGACY_CONFLICT, "Conflicting concurrent payment request"
        ) from error
    return payment_view(db, payment, replayed=False)
