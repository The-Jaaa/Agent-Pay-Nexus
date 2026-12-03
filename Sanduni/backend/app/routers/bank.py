import json
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..common import as_float, audit, iso, mandate_view, trace_for_checkout, uid
from ..database import get_db
from ..models import Account, Checkout, LedgerEntry, Mandate, PaymentTransaction, Receipt, Signature
from ..schemas import PaymentAuthorization
from ..security import digest, verify_signature


router = APIRouter()


@router.get("/api/bank/accounts")
def list_accounts(db: Session = Depends(get_db)):
    rows = db.scalars(select(Account)).all()
    return [{"id": row.id, "owner_id": row.owner_id, "masked_number": row.masked_number, "balance": as_float(row.balance), "limit": as_float(row.payment_limit), "currency": row.currency, "status": row.status} for row in rows]


@router.get("/api/bank/pending-mandates")
def pending_payment_mandates(db: Session = Depends(get_db)):
    rows = db.scalars(select(Mandate).where(Mandate.mandate_type == "PaymentMandate", Mandate.status == "user_authorized").order_by(Mandate.created_at.desc())).all()
    return [mandate_view(db, row) for row in rows]


@router.post("/api/bank/authorize")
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


@router.get("/api/bank/transactions")
def list_transactions(db: Session = Depends(get_db)):
    return [payment_view(db, row, False) for row in db.scalars(select(PaymentTransaction).order_by(PaymentTransaction.created_at.desc())).all()]


@router.get("/api/bank/ledger")
def list_ledger(db: Session = Depends(get_db)):
    rows = db.scalars(select(LedgerEntry).order_by(LedgerEntry.created_at.desc())).all()
    return [{"id": row.id, "transaction_id": row.transaction_id, "account_id": row.account_id, "amount": as_float(row.amount), "type": row.entry_type, "balance_after": as_float(row.balance_after), "created_at": iso(row.created_at)} for row in rows]
