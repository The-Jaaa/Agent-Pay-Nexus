import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import audit, checkout_view, mandate_view, trace_for_checkout, uid
from ..contracts import BankRequest, PaymentResult, ReviewCreation, SignedCheckout, WalletDecision, money, timestamp
from ..database import get_db, write_db
from ..models import (
    ApprovalRequest,
    Cart,
    Checkout,
    CheckoutSnapshot,
    Mandate,
    MockCredential,
    Product,
    SessionProgress,
    ShoppingSession,
    Signature,
    WalletReview,
    now_utc,
)
from ..schemas import ApprovalDecision, RejectionDecision
from ..security import TRUSTED_SURFACE_KEY_ID, TRUSTED_SURFACE_SIGNING_SECRET, digest, require_checkout_claims, sign, signed_mandate
from ..transport import bind_trace, error_payload, fail, service_access, trace_id
from .bank import authorize
from .merchant import locked_snapshot, review_terms_current, settle_payment, withdraw_checkout
from .shopping import get_session, handle_mandates, payment_outcome, record_handoff


router = APIRouter()


@router.get("/api/wallet/reviews")
def wallet_reviews(db: Session = Depends(get_db)):
    reviews = [(timestamp(row.created_at), review_projection(db, row)) for row in db.scalars(select(WalletReview))]
    for row in db.scalars(select(Checkout).where(Checkout.status.in_(["pending_approval", "approved"]))):
        legacy = checkout_view(db, row)
        legacy.update(review_id=row.id, total=money(row.total), expires_at=timestamp(row.expires_at))
        reviews.append((timestamp(row.created_at), legacy))
    return [view for _, view in sorted(reviews, key=lambda item: item[0], reverse=True)]


def approve_legacy(checkout_id: str, body: ApprovalDecision, db: Session):
    checkout = db.get(Checkout, checkout_id)
    credential = db.get(MockCredential, body.credential_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval or not credential or not credential.active:
        raise HTTPException(status_code=404, detail="Checkout, approval request or credential not found")
    if checkout.status == "rejected":
        fail(409, "decision_conflict", "A rejected checkout cannot be approved")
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


def reject_legacy(checkout_id: str, body: RejectionDecision, db: Session):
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
    rows = [(timestamp(row.created_at), mandate_view(db, row)) for row in db.scalars(select(Mandate))]
    rows.extend((timestamp(review.created_at), mandate) for review in db.scalars(select(WalletReview))
                for mandate in mandate_projections(review))
    return [view for _, view in sorted(rows, key=lambda item: item[0], reverse=True)]


def create_review(db: Session, body: ReviewCreation, trace: str, cart_id: str) -> tuple[WalletReview, bool]:
    claims = require_checkout_claims(body.checkout_jwt)
    if claims is None or claims.checkout_id != body.checkout_id:
        fail(422, "invalid_checkout_jwt", "Checkout evidence could not be verified")
    if datetime.fromisoformat(claims.expires_at) <= now_utc():
        fail(409, "checkout_expired", "Checkout has expired")
    checkout_hash = digest(claims.model_dump())
    evidence = {"checkout_id": claims.checkout_id, "checkout_hash": checkout_hash, "currency": claims.currency}
    expected = {
        "checkout": {**evidence, "total": claims.total},
        "payment": {**evidence, "merchant_id": claims.merchant_id, "amount": claims.total},
    }
    if body.mandate_content.model_dump() != expected:
        fail(422, "review_binding_mismatch", "Mandate content differs from signed checkout terms")
    prior = db.scalar(select(WalletReview).where(WalletReview.checkout_id == body.checkout_id).with_for_update())
    if prior:
        if (prior.trace_id, prior.session_id, prior.checkout_hash, prior.cart_id) != (
            trace, body.session_id, checkout_hash, cart_id,
        ):
            fail(409, "review_conflict", "Checkout is already linked to a different review")
        return prior, False
    row = WalletReview(id=uid("review"), checkout_id=body.checkout_id, cart_id=cart_id, session_id=body.session_id,
                       trace_id=trace, checkout_hash=checkout_hash, checkout_jwt=body.checkout_jwt, mandate_content=expected)
    db.add(row)
    db.flush()
    audit(db, "secure-wallet", "checkout.review.requested", "pending", trace, {"checkout_id": row.checkout_id})
    return row, True


@router.post("/api/wallet/reviews", status_code=201, dependencies=[service_access("shopping-agent")])
def review_endpoint(body: ReviewCreation, request: Request, db: Session = Depends(write_db)):
    session = get_session(db, body.session_id, lock=True)
    bind_trace(request, session.trace_id)
    # Verify the signed transport before resolving any Merchant metadata.
    claims = require_checkout_claims(body.checkout_jwt)
    if claims is None or claims.checkout_id != body.checkout_id:
        fail(422, "invalid_checkout_jwt", "Checkout evidence could not be verified")
    snapshot, cart = locked_snapshot(db, body.checkout_id)
    if cart.session_id != session.id or snapshot.checkout_hash != digest(claims.model_dump()):
        fail(422, "review_binding_mismatch", "Checkout does not belong to this shopping session")
    row, created = create_review(db, body, trace_id(request), cart.id)
    if created:
        if snapshot.status != "pending_approval":
            fail(409, "checkout_terms_changed", "Start a fresh checkout review")
        record_handoff(db, session, snapshot.id)
    return {"review_id": row.id}


def needs_fresh_review(db: Session, checkout_id: str) -> bool:
    review = db.scalar(select(WalletReview).where(WalletReview.checkout_id == checkout_id))
    return bool(review and (review.status in {"rejected", "expired"} or review.mandate_verification == "rejected"))


def review_projection(db: Session, review: WalletReview) -> dict:
    claims = require_checkout_claims(review.checkout_jwt)
    evidence = review.mandate_content
    snapshot = db.get(CheckoutSnapshot, review.checkout_id)
    session = db.get(ShoppingSession, review.session_id)
    items = []
    for item in (snapshot.items if snapshot else []):
        product_id = item["product_id"]
        product = db.get(Product, product_id)
        items.append({
            "product_id": product_id,
            "name": product.name if product else product_id,
            "quantity": item["quantity"],
            "unit_price": item["unit_price"],
        })
    return {
        "id": review.checkout_id, "review_id": review.id, "cart_id": review.cart_id, "trace_id": review.trace_id,
        "merchant_id": evidence["payment"]["merchant_id"], "total": evidence["checkout"]["total"],
        "currency": evidence["checkout"]["currency"], "status": "pending_approval" if review.status == "pending" else review.status,
        "expires_at": claims.expires_at if claims else None, "checkout_hash": review.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT", "approval_status": review.status,
        "items": items, "budget": money(session.budget) if session else None,
    }


def mandate_projections(review: WalletReview) -> list[dict]:
    consumed = bool(review.payment_result and review.payment_result["outcome"] == "approved")
    return [
        {
            "id": item["id"], "type": item["type"], "checkout_id": review.checkout_id,
            "status": "consumed" if consumed and item["type"] == "PaymentMandate" else "user_authorized",
            "payload_hash": item["payload_hash"], "signer_role": item["signer_role"], "key_id": item["key_id"],
        }
        for item in review.signed_mandates
    ]


def approval_response(review: WalletReview, replayed: bool) -> dict:
    response = {
        "checkout_id": review.checkout_id, "status": review.status, "replayed": replayed,
        "mandate_verification": review.mandate_verification,
        "payment_outcome": review.payment_result["outcome"] if review.payment_result else "not_submitted",
        "mandates": mandate_projections(review),
    }
    if review.merchant_result:
        response["order"] = review.merchant_result
    return response


def review_and_session(db: Session, identifier: str, request: Request):
    review = db.get(WalletReview, identifier)
    if review is None:
        return None, None
    session = get_session(db, review.session_id, lock=True)
    db.refresh(review, with_for_update=True)
    bind_trace(request, review.trace_id)
    return review, session


def forward_result(db: Session, review: WalletReview, session, result: PaymentResult) -> dict:
    evidence = result.model_dump(exclude_none=True)
    if review.payment_result and review.payment_result != evidence:
        fail(409, "payment_evidence_conflict", "Review already has different payment evidence")
    if review.merchant_result:
        return {**review.merchant_result, "replayed": True}
    expected = review.mandate_content["payment"]
    if (review.status != "approved" or review.mandate_verification != "accepted"
            or (result.checkout_id, result.checkout_hash, result.amount, result.currency) !=
            (review.checkout_id, review.checkout_hash, expected["amount"], expected["currency"])):
        fail(409, "payment_binding_mismatch", "Payment does not match the verified Wallet review")
    forwarded = settle_payment(db, result, review.trace_id)
    review.payment_result = evidence
    review.merchant_result = forwarded
    payment_outcome(db, session, forwarded)
    audit(db, "secure-wallet", "payment.result.forwarded", "success", review.trace_id,
          {"checkout_id": review.checkout_id, "merchant_status": forwarded["status"]}, result.transaction_id)
    return forwarded


def approve_review(db: Session, review: WalletReview, session, body: ApprovalDecision) -> dict:
    if review.status == "approved":
        if review.credential_id != body.credential_id:
            fail(409, "decision_conflict", "Review was approved using a different credential")
        return approval_response(review, True)
    if review.status == "rejected":
        fail(409, "decision_conflict", "A rejected review cannot be approved")
    credential = db.get(MockCredential, body.credential_id)
    if not credential or not credential.active or credential.owner_id != session.shopper_id:
        fail(404, "credential_not_found", "Active approval credential not found for this shopper")
    claims = require_checkout_claims(review.checkout_jwt)
    if (claims is None or digest(claims.model_dump()) != review.checkout_hash
            or datetime.fromisoformat(claims.expires_at) <= now_utc()):
        if review.status != "expired":
            review.status = "expired"
            audit(db, "secure-wallet", "checkout.approval", "failure", review.trace_id,
                  {"checkout_id": review.checkout_id, "reason": "checkout_expired"})
        fail(409, "checkout_expired", "Checkout evidence expired or is no longer valid")
    if not review_terms_current(db, review.checkout_id, review.trace_id):
        review.status = "rejected"
        handle_mandates(db, session, WalletDecision(checkout_id=review.checkout_id, decision="rejected"))
        audit(db, "secure-wallet", "checkout.approval", "failure", review.trace_id,
              {"checkout_id": review.checkout_id, "reason": "checkout_terms_changed"})
        fail(409, "checkout_terms_changed", "Checkout terms have changed. Request a fresh review")
    account_id = os.getenv("DEMO_WALLET_ACCOUNT_ID", "account-demo")
    checkout = signed_mandate(uid("mandate"), "CheckoutMandate", {
        **review.mandate_content["checkout"], "decision": "approved", "expires_at": claims.expires_at,
    })
    payment = signed_mandate(uid("mandate"), "PaymentMandate", {
        **review.mandate_content["payment"], "checkout_mandate_id": checkout["id"],
        "account_id": account_id, "expires_at": claims.expires_at,
    })
    review.signed_mandates = [checkout, payment]
    review.credential_id, review.status = credential.id, "approved"
    audit(db, "secure-wallet", "checkout.approved", "success", review.trace_id, {"checkout_id": review.checkout_id})
    decision = handle_mandates(db, session, WalletDecision(
        checkout_id=review.checkout_id, decision="approved", checkout_mandate=SignedCheckout.model_validate(checkout),
    ))
    review.mandate_verification = decision["result"]
    if decision["accepted"]:
        result = authorize(db, BankRequest(payment_mandate=payment, account_id=account_id,
                                          idempotency_key=f"authorize-{review.id}"), review.trace_id)
        forward_result(db, review, session, PaymentResult.model_validate(result))
    return approval_response(review, False)


@router.post("/api/wallet/reviews/{id}/approve")
def approve_checkout(id: str, body: ApprovalDecision, request: Request, db: Session = Depends(write_db)):
    review, session = review_and_session(db, id, request)
    if review is None:
        return approve_legacy(id, body, db)
    try:
        return approve_review(db, review, session, body)
    except HTTPException as exc:
        if error_payload(exc)["code"] in {"checkout_expired", "checkout_terms_changed"}:
            return JSONResponse(error_payload(exc), status_code=exc.status_code)
        raise


@router.post("/api/wallet/reviews/{id}/reject")
def reject_checkout(id: str, body: RejectionDecision, request: Request, db: Session = Depends(write_db)):
    review, session = review_and_session(db, id, request)
    if review is None:
        return reject_legacy(id, body, db)
    if review.status == "approved":
        fail(409, "decision_conflict", "An approved review cannot be rejected")
    if review.status != "rejected":
        review.status = "rejected"
        handle_mandates(db, session, WalletDecision(checkout_id=review.checkout_id, decision="rejected"))
        withdraw_checkout(db, review.checkout_id, review.trace_id, body.reason)
        audit(db, "secure-wallet", "checkout.rejected", "rejected", review.trace_id,
              {"checkout_id": review.checkout_id, "reason": body.reason})
    return {"checkout_id": review.checkout_id, "status": "rejected"}


@router.post("/api/wallet/payment-results", dependencies=[service_access("secure-wallet")])
def payment_result_endpoint(body: PaymentResult, request: Request, db: Session = Depends(write_db)):
    identifier = db.scalar(select(WalletReview.id).where(WalletReview.checkout_id == body.checkout_id))
    if identifier is None:
        fail(404, "review_not_found", "Wallet review not found")
    review, session = review_and_session(db, identifier, request)
    return forward_result(db, review, session, body)
