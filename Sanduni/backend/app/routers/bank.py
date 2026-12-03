import json
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..common import as_float, audit, mandate_view, trace_for_checkout, uid
from ..contracts import BankRequest, money, timestamp
from ..database import get_db, write_db
from ..models import Account, BankAuthorization, Checkout, LedgerEntry, Mandate, PaymentTransaction, Receipt, Signature, now_utc
from ..schemas import PaymentAuthorization
from ..security import digest, verify_envelope, verify_signature
from ..transport import error_payload, fail, permitted_caller, trace_id


router = APIRouter()


@router.get("/api/bank/accounts")
def list_accounts(db: Session = Depends(get_db)):
    rows = db.scalars(select(Account)).all()
    return [{"id": row.id, "owner_id": row.owner_id, "masked_number": row.masked_number,
             "balance": money(row.balance), "limit": money(row.payment_limit), "daily_limit": money(row.daily_limit),
             "currency": row.currency, "status": row.status} for row in rows]


@router.get("/api/bank/pending-mandates", include_in_schema=False)
def pending_payment_mandates(db: Session = Depends(get_db)):
    rows = db.scalars(select(Mandate).where(Mandate.mandate_type == "PaymentMandate", Mandate.status == "user_authorized").order_by(Mandate.created_at.desc())).all()
    return [mandate_view(db, row) for row in rows]


def authorize_legacy(body: PaymentAuthorization, db: Session):
    mandate = db.get(Mandate, body.payment_mandate_id)
    account = db.get(Account, body.account_id, with_for_update=True)
    if not mandate or mandate.mandate_type != "PaymentMandate" or not account:
        raise HTTPException(status_code=404, detail="Payment mandate or account not found")
    payload = json.loads(mandate.payload_json)
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    checkout = db.get(Checkout, mandate.checkout_id)
    trace_id = trace_for_checkout(db, checkout)
    if db.scalar(select(BankAuthorization.id).where(BankAuthorization.idempotency_key == body.idempotency_key)):
        audit(db, "mock-bank", "payment.idempotency_conflict", "failure", trace_id)
        fail(409, "idempotency_conflict", "Idempotency key already belongs to a different request")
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
    elif daily_spent(db, account.id) + amount > account.daily_limit:
        payment = record_payment(db, checkout, mandate, account, body.idempotency_key, request_hash, amount, "declined", "daily_limit_exceeded")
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


@router.get("/api/bank/transactions")
def list_transactions(db: Session = Depends(get_db)):
    legacy = [
        (timestamp(row.created_at), payment_view(db, row, False) | {"amount": money(row.amount), "currency": "USD"})
        for row in db.scalars(select(PaymentTransaction))
    ]
    current = [
        (timestamp(row.created_at), {
            "id": row.id, "checkout_id": row.checkout_id, "amount": money(row.amount), "currency": row.currency,
            "status": "completed", "outcome": row.outcome, "reason": row.reason, "idempotency_key": row.idempotency_key,
            "receipt_reference": row.receipt_reference, "replayed": False,
        }) for row in db.scalars(select(BankAuthorization))
    ]
    return [value for _, value in sorted(legacy + current, key=lambda entry: entry[0], reverse=True)]


@router.get("/api/bank/ledger")
def list_ledger(db: Session = Depends(get_db)):
    rows = [
        {"id": row.id, "transaction_id": row.transaction_id, "account_id": row.account_id, "amount": money(row.amount),
         "currency": "USD", "type": row.entry_type, "balance_after": money(row.balance_after),
         "created_at": timestamp(row.created_at)}
        for row in db.scalars(select(LedgerEntry))
    ]
    rows.extend(
        {"id": row.ledger_id, "transaction_id": row.id, "account_id": row.account_id, "amount": money(row.amount),
         "currency": row.currency, "type": "debit", "balance_after": money(row.balance_after),
         "created_at": timestamp(row.created_at)}
        for row in db.scalars(select(BankAuthorization).where(BankAuthorization.ledger_id.is_not(None)))
    )
    return sorted(rows, key=lambda row: row["created_at"], reverse=True)


def daily_spent(db: Session, account_id: str) -> Decimal:
    start = now_utc().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    total = Decimal("0")
    for table, approved in ((BankAuthorization, BankAuthorization.outcome == "approved"),
                            (LedgerEntry, LedgerEntry.entry_type == "debit")):
        total += db.scalar(select(func.coalesce(func.sum(table.amount), 0)).where(
            table.account_id == account_id, table.created_at >= start, table.created_at < end, approved,
        ))
    return total


def payment_result(row: BankAuthorization, replayed: bool) -> dict:
    result = {
        "transaction_id": row.id, "checkout_id": row.checkout_id, "checkout_hash": row.checkout_hash,
        "amount": money(row.amount), "currency": row.currency, "outcome": row.outcome, "replayed": replayed,
    }
    if row.reason:
        result["reason"] = row.reason
    if row.receipt_reference:
        result["receipt_reference"] = row.receipt_reference
    return result


def payment_reason(db: Session, body: BankRequest, account: Account) -> tuple[str, str | None]:
    mandate, payload = body.payment_mandate, body.payment_mandate.payload
    amount = Decimal(payload.amount)
    try:
        expires = datetime.fromisoformat(payload.expires_at)
    except ValueError:
        expires = None
    if (not verify_envelope(mandate) or amount <= 0 or payload.account_id != account.id
            or payload.currency != account.currency or expires is None or expires.tzinfo is None):
        return "rejected", "invalid_mandate"
    if expires <= now_utc():
        return "rejected", "mandate_expired"
    if mandate.id == payload.checkout_mandate_id or db.scalar(select(BankAuthorization.id).where(or_(
        BankAuthorization.approved_mandate_id == mandate.id,
        BankAuthorization.approved_checkout_id == payload.checkout_id,
    ))):
        return "rejected", "mandate_already_used"
    if account.status != "active":
        return "declined", "account_inactive"
    if amount > account.payment_limit:
        return "declined", "payment_limit_exceeded"
    if daily_spent(db, account.id) + amount > account.daily_limit:
        return "declined", "daily_limit_exceeded"
    if amount > account.balance:
        return "declined", "insufficient_funds"
    return "approved", None


def authorize(db: Session, body: BankRequest, trace: str) -> dict:
    account = db.get(Account, body.account_id, with_for_update=True)
    if account is None:
        fail(404, "account_not_found", "Account not found")
    mandate, payload = body.payment_mandate, body.payment_mandate.payload
    evidence_hash = digest({"account_id": account.id, "payment_mandate": mandate.model_dump()})
    prior = db.scalar(select(BankAuthorization).where(BankAuthorization.idempotency_key == body.idempotency_key))
    legacy_key = db.scalar(select(PaymentTransaction.id).where(PaymentTransaction.idempotency_key == body.idempotency_key))
    if legacy_key or (prior and (prior.request_hash != evidence_hash or prior.trace_id != trace)):
        audit(db, "mock-bank", "payment.idempotency_conflict", "failure", trace,
              transaction_id=prior.id if prior else legacy_key)
        fail(409, "idempotency_conflict", "Idempotency key already belongs to a different request")
    if prior:
        audit(db, "mock-bank", "payment.result.replayed", prior.outcome, trace, transaction_id=prior.id)
        return payment_result(prior, True)
    outcome, reason = payment_reason(db, body, account)
    amount = Decimal(payload.amount)
    row = BankAuthorization(
        id=uid("payment"), checkout_id=payload.checkout_id, checkout_hash=payload.checkout_hash,
        mandate_id=mandate.id, account_id=account.id, trace_id=trace, idempotency_key=body.idempotency_key,
        request_hash=evidence_hash, amount=amount, currency=payload.currency, outcome=outcome, reason=reason,
    )
    if outcome == "approved":
        account.balance -= amount
        row.balance_after = account.balance
        row.ledger_id = uid("ledger")
        row.receipt_reference = f"RCP-{uuid4().hex[:10].upper()}"
        row.approved_checkout_id, row.approved_mandate_id = payload.checkout_id, mandate.id
    db.add(row)
    db.flush()
    audit(db, "mock-bank", "payment.authorization", outcome, trace, {"amount": payload.amount, "reason": reason}, row.id)
    return payment_result(row, False)


@router.post("/api/bank/authorize")
def authorize_payment(body: BankRequest | PaymentAuthorization, request: Request, db: Session = Depends(write_db)):
    if permitted_caller(request) != "secure-wallet":
        fail(403, "forbidden_caller", "Only Secure Wallet may authorize a signed PaymentMandate")
    try:
        if isinstance(body, BankRequest):
            return authorize(db, body, trace_id(request))
        return authorize_legacy(body, db)
    except HTTPException as exc:
        # Keep the rejected retry's audit record. No payment or debit was staged.
        if error_payload(exc)["code"] == "idempotency_conflict":
            return JSONResponse(error_payload(exc), status_code=exc.status_code)
        raise
