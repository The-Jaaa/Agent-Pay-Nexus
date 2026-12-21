"""Common identifiers, serialization helpers, and audit event recording."""

import json
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import ApprovalRequest, AuditEvent, Cart, Checkout, Mandate, ShoppingSession, Signature, now_utc
from .observability import EVENTS, OUTCOMES, redact


def uid(prefix: str) -> str:
    """Return a new prefixed identifier for a demo entity."""
    return f"{prefix}_{uuid4().hex[:12]}"


def as_float(value) -> float:
    """Convert an amount to the legacy numeric response format; falsey values become zero."""
    return float(value or 0)


def iso(value: datetime | None) -> str | None:
    """Return an ISO timestamp for a datetime, or None when it is absent."""
    return value.isoformat() if value else None


def trace_for_checkout(db: Session, checkout: Checkout) -> str:
    """Look up the trace associated with a checkout, falling back to trace-unknown."""
    cart = db.get(Cart, checkout.cart_id)
    session = db.get(ShoppingSession, cart.session_id) if cart else None
    return session.trace_id if session else "trace-unknown"


def audit(
    db: Session,
    component: str,
    event_type: str,
    outcome: str,
    trace_id: str,
    details: dict | None = None,
    transaction_id: str | None = None,
) -> None:
    """Stage a redacted audit event in the caller's transaction.

    Raise ValueError for an unsupported component, event type, or outcome.
    """
    if event_type not in EVENTS.get(component, set()) or outcome not in OUTCOMES:
        raise ValueError("Unrecognized audit event")
    clean = redact(details or {})
    created_at = now_utc()
    # Preserve write order even if the clock repeats or moves backwards.
    last_audit_at = db.info.get("last_audit_at")
    if last_audit_at is not None:
        created_at = max(created_at, last_audit_at + timedelta(microseconds=1))
    db.add(
        AuditEvent(
            id=uid("evt"),
            trace_id=trace_id,
            transaction_id=transaction_id,
            component=component,
            event_type=event_type,
            outcome=outcome,
            details_json=json.dumps(clean, sort_keys=True, default=str),
            created_at=created_at,
        )
    )
    db.info["last_audit_at"] = created_at


def checkout_view(db: Session, checkout: Checkout) -> dict:
    """Return the legacy checkout response with its optional approval status."""
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout.id))
    return {
        "id": checkout.id,
        "cart_id": checkout.cart_id,
        "merchant_id": checkout.merchant_id,
        "total": as_float(checkout.total),
        "currency": checkout.currency,
        "status": checkout.status,
        "expires_at": iso(checkout.expires_at),
        "checkout_hash": checkout.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT",
        "approval_status": approval.status if approval else None,
    }


def mandate_view(db: Session, mandate: Mandate) -> dict:
    """Return mandate metadata and signer information without the signed payload."""
    signature = db.scalar(select(Signature).where(Signature.mandate_id == mandate.id))
    return {
        "id": mandate.id,
        "type": mandate.mandate_type,
        "checkout_id": mandate.checkout_id,
        "status": mandate.status,
        "payload_hash": mandate.payload_hash,
        "signer_role": signature.signer_role if signature else None,
        "key_id": signature.key_id if signature else None,
    }
