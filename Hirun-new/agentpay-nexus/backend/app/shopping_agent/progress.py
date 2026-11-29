"""Shopping Agent progress: the session timeline (UML PROGRESS_UPDATE) and the trace that links every step."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import iso, money, uid
from ..models import Checkout, PaymentTransaction, SessionProgress, ShoppingSession

PAYMENT_REASONS = {
    "insufficient_funds": "insufficient funds", "payment_limit_exceeded": "over the per-payment limit",
    "daily_limit_exceeded": "over the daily limit", "account_inactive": "the account is not active",
}


def add_progress(db: Session, session: ShoppingSession, step: str, message: str) -> None:
    """Record one step. The Merchant and Wallet call this too, for their steps in the shopper's purchase."""
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, trace_id=session.trace_id, step=step, message=message))


def trace_for_checkout(db: Session, checkout: Checkout) -> str:
    session = db.get(ShoppingSession, checkout.session_id)
    return session.trace_id if session else "trace-unknown"


def progress_rows(db: Session, session_id: str) -> list[SessionProgress]:
    return list(db.scalars(select(SessionProgress).where(SessionProgress.session_id == session_id).order_by(SessionProgress.created_at)).all())


def progress_view(row: SessionProgress) -> dict:
    return {"step": row.step, "message": row.message, "trace_id": row.trace_id, "created_at": iso(row.created_at)}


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
