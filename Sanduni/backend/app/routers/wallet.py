import json
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import audit, checkout_view, mandate_view, trace_for_checkout, uid
from ..database import get_db
from ..models import (
    ApprovalRequest,
    Cart,
    Checkout,
    Mandate,
    MockCredential,
    SessionProgress,
    ShoppingSession,
    Signature,
    now_utc,
)
from ..schemas import ApprovalDecision, RejectionDecision
from ..security import TRUSTED_SURFACE_KEY_ID, TRUSTED_SURFACE_SIGNING_SECRET, digest, sign


router = APIRouter()


@router.get("/api/wallet/reviews")
def wallet_reviews(db: Session = Depends(get_db)):
    rows = db.scalars(select(Checkout).where(Checkout.status.in_(["pending_approval", "approved"])).order_by(Checkout.created_at.desc())).all()
    return [checkout_view(db, row) for row in rows]


@router.post("/api/wallet/reviews/{checkout_id}/approve")
def approve_checkout(checkout_id: str, body: ApprovalDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    credential = db.get(MockCredential, body.credential_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval or not credential or not credential.active:
        raise HTTPException(status_code=404, detail="Checkout, approval request or credential not found")
    if checkout.status == "approved":
        mandates = db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id)).all()
        return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, row) for row in mandates], "replayed": True}
    expires = checkout.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires <= now_utc():
        checkout.status = "expired"
        approval.status = "expired"
        audit(db, "secure-wallet", "checkout.approval", "failure", trace_for_checkout(db, checkout), {"reason": "checkout_expired"})
        db.commit()
        raise HTTPException(status_code=409, detail="Checkout has expired")
    checkout_payload = {"checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash, "total": str(checkout.total), "currency": checkout.currency, "decision": "approved"}
    checkout_mandate = create_signed_mandate(db, "CheckoutMandate", checkout, checkout_payload)
    payment_payload = {"checkout_id": checkout.id, "checkout_mandate_id": checkout_mandate.id, "amount": str(checkout.total), "currency": checkout.currency, "merchant_id": checkout.merchant_id}
    payment_mandate = create_signed_mandate(db, "PaymentMandate", checkout, payment_payload)
    approval.status = "approved"
    approval.decided_at = now_utc()
    checkout.status = "approved"
    cart = db.get(Cart, checkout.cart_id)
    shopping = db.get(ShoppingSession, cart.session_id)
    shopping.status = "approved_for_payment"
    db.add(SessionProgress(id=uid("progress"), session_id=shopping.id, step="user_approved", message="The Trusted Surface recorded explicit approval of the exact terms"))
    audit(db, "secure-wallet", "checkout.approved", "success", shopping.trace_id, {"checkout_id": checkout.id, "credential": credential.masked_value})
    db.commit()
    return {"checkout_id": checkout.id, "status": "approved", "mandates": [mandate_view(db, checkout_mandate), mandate_view(db, payment_mandate)], "replayed": False}


def create_signed_mandate(db: Session, mandate_type: str, checkout: Checkout, payload: dict) -> Mandate:
    mandate = Mandate(id=uid("mandate"), mandate_type=mandate_type, checkout_id=checkout.id, status="user_authorized", payload_json=json.dumps(payload, sort_keys=True), payload_hash=digest(payload))
    db.add(mandate)
    db.flush()
    db.add(Signature(id=uid("signature"), mandate_id=mandate.id, signer_role="TrustedSurface(UserAuthorized)", key_id=TRUSTED_SURFACE_KEY_ID, value=sign(payload, TRUSTED_SURFACE_SIGNING_SECRET)))
    return mandate


@router.post("/api/wallet/reviews/{checkout_id}/reject")
def reject_checkout(checkout_id: str, body: RejectionDecision, db: Session = Depends(get_db)):
    checkout = db.get(Checkout, checkout_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval:
        raise HTTPException(status_code=404, detail="Checkout not found")
    if checkout.status == "approved":
        raise HTTPException(status_code=409, detail="An approved checkout cannot be rejected")
    checkout.status = "rejected"
    approval.status = "rejected"
    approval.decided_at = now_utc()
    audit(db, "secure-wallet", "checkout.rejected", "success", trace_for_checkout(db, checkout), {"reason": body.reason})
    db.commit()
    return {"checkout_id": checkout.id, "status": "rejected"}


@router.get("/api/wallet/mandates")
def list_mandates(db: Session = Depends(get_db)):
    return [mandate_view(db, row) for row in db.scalars(select(Mandate).order_by(Mandate.created_at.desc())).all()]
