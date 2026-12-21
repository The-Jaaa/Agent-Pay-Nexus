"""Validate checkout terms and coordinate Secure Wallet decisions and mandates."""

import json
import logging
import os
from collections.abc import Callable
from contextlib import contextmanager
from datetime import UTC, datetime
from http import HTTPStatus

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import audit, checkout_view, mandate_view, trace_for_checkout, uid
from ..constants import AuthorizationStatus, CheckoutStatus, MandateType, ReviewStatus, SessionStatus
from ..contracts import BankRequest, CheckoutClaims, PaymentResult, money, timestamp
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
from ..routers.bank import authorize
from ..routers.merchant import locked_snapshot, review_terms_current, settle_payment, withdraw_checkout
from ..security import (
    SIGNER_ROLE,
    TRUSTED_SURFACE_KEY_ID,
    TRUSTED_SURFACE_SIGNING_SECRET,
    digest,
    require_checkout_claims,
    sign,
    signed_mandate,
)
from ..transport import error_payload
from . import shopping_service as shopping

logger = logging.getLogger(__name__)
WALLET_COMPONENT = "secure-wallet"
DEFAULT_ACCOUNT_ID = "account-demo"
USER_AUTHORIZED = "user_authorized"
CONSUMED = "consumed"
MANDATE_ACCEPTED = "accepted"
NOT_SUBMITTED = "not_submitted"
CHECKOUT_EXPIRED = "checkout_expired"
CHECKOUT_TERMS_CHANGED = "checkout_terms_changed"


class WalletError(Exception):
    """Carry an existing Wallet error code, message and status to the caller."""

    def __init__(self, status_code: int, code: str, detail: str, *, headers: dict[str, str] | None = None):
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail
        self.headers = headers


@contextmanager
def _component_errors():
    # Other components still expose some of their service helpers through HTTP exceptions.
    try:
        yield
    except HTTPException as exc:
        payload = error_payload(exc)
        logger.debug("Wallet component request failed (%s).", payload["code"])
        raise WalletError(exc.status_code, payload["code"], payload["detail"], headers=exc.headers) from exc
    except shopping.ShoppingError as exc:
        logger.debug("Wallet Shopping request failed (%s).", exc.code)
        raise WalletError(exc.status_code, exc.code, exc.detail) from exc


def list_reviews(db: Session) -> list[dict]:
    """Return modern and legacy Wallet reviews in reverse creation order."""
    reviews = [
        (timestamp(row.created_at), review_projection(db, row)) for row in db.scalars(select(WalletReview))
    ]
    for row in db.scalars(
        select(Checkout).where(
            Checkout.status.in_([CheckoutStatus.PENDING_APPROVAL.value, CheckoutStatus.APPROVED.value])
        )
    ):
        legacy = checkout_view(db, row)
        legacy.update(review_id=row.id, total=money(row.total), expires_at=timestamp(row.expires_at))
        reviews.append((timestamp(row.created_at), legacy))
    return [view for _, view in sorted(reviews, key=lambda item: item[0], reverse=True)]


def approve_legacy(db: Session, checkout_id: str, credential_id: str) -> dict:
    """Sign a legacy checkout once or raise WalletError when it cannot be approved."""
    checkout = db.get(Checkout, checkout_id)
    credential = db.get(MockCredential, credential_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval or not credential or not credential.active:
        raise WalletError(
            HTTPStatus.NOT_FOUND, "not_found", "Checkout, approval request or credential not found"
        )
    if checkout.status == CheckoutStatus.REJECTED:
        raise WalletError(HTTPStatus.CONFLICT, "decision_conflict", "A rejected checkout cannot be approved")
    if checkout.status == CheckoutStatus.APPROVED:
        mandates = db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id)).all()
        return {
            "checkout_id": checkout.id,
            "status": CheckoutStatus.APPROVED.value,
            "mandates": [mandate_view(db, row) for row in mandates],
            "replayed": True,
        }
    expires = checkout.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=UTC)
    if expires <= now_utc():
        checkout.status = CheckoutStatus.EXPIRED.value
        approval.status = ReviewStatus.EXPIRED.value
        audit(
            db,
            WALLET_COMPONENT,
            "checkout.approval",
            "failure",
            trace_for_checkout(db, checkout),
            {"reason": CHECKOUT_EXPIRED},
        )
        db.commit()
        raise WalletError(HTTPStatus.CONFLICT, "conflict", "Checkout has expired")
    checkout_payload = {
        "checkout_id": checkout.id,
        "checkout_hash": checkout.checkout_hash,
        "total": str(checkout.total),
        "currency": checkout.currency,
        "decision": ReviewStatus.APPROVED.value,
    }
    checkout_mandate = create_signed_mandate(db, MandateType.CHECKOUT.value, checkout, checkout_payload)
    payment_payload = {
        "checkout_id": checkout.id,
        "checkout_mandate_id": checkout_mandate.id,
        "amount": str(checkout.total),
        "currency": checkout.currency,
        "merchant_id": checkout.merchant_id,
    }
    payment_mandate = create_signed_mandate(db, MandateType.PAYMENT.value, checkout, payment_payload)
    approval.status = ReviewStatus.APPROVED.value
    approval.decided_at = now_utc()
    checkout.status = CheckoutStatus.APPROVED.value
    cart = db.get(Cart, checkout.cart_id)
    shopping_session = db.get(ShoppingSession, cart.session_id)
    shopping_session.status = SessionStatus.APPROVED_FOR_PAYMENT.value
    db.add(
        SessionProgress(
            id=uid("progress"),
            session_id=shopping_session.id,
            step="user_approved",
            message="The Trusted Surface recorded explicit approval of the exact terms",
        )
    )
    audit(
        db,
        WALLET_COMPONENT,
        "checkout.approved",
        "success",
        shopping_session.trace_id,
        {"checkout_id": checkout.id, "credential": credential.masked_value},
    )
    db.commit()
    return {
        "checkout_id": checkout.id,
        "status": CheckoutStatus.APPROVED.value,
        "mandates": [mandate_view(db, checkout_mandate), mandate_view(db, payment_mandate)],
        "replayed": False,
    }


def create_signed_mandate(db: Session, mandate_type: str, checkout: Checkout, payload: dict) -> Mandate:
    """Persist a legacy mandate and its HMAC signature for the supplied checkout and payload."""
    mandate = Mandate(
        id=uid("mandate"),
        mandate_type=mandate_type,
        checkout_id=checkout.id,
        status=USER_AUTHORIZED,
        payload_json=json.dumps(payload, sort_keys=True),
        payload_hash=digest(payload),
    )
    db.add(mandate)
    db.flush()
    db.add(
        Signature(
            id=uid("signature"),
            mandate_id=mandate.id,
            signer_role=SIGNER_ROLE,
            key_id=TRUSTED_SURFACE_KEY_ID,
            value=sign(payload, TRUSTED_SURFACE_SIGNING_SECRET),
        )
    )
    return mandate


def reject_legacy(db: Session, checkout_id: str, reason: str) -> dict:
    """Record a legacy rejection or raise WalletError for missing or already approved checkouts."""
    checkout = db.get(Checkout, checkout_id)
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.checkout_id == checkout_id))
    if not checkout or not approval:
        raise WalletError(HTTPStatus.NOT_FOUND, "not_found", "Checkout not found")
    if checkout.status == CheckoutStatus.APPROVED:
        raise WalletError(HTTPStatus.CONFLICT, "conflict", "An approved checkout cannot be rejected")
    checkout.status = CheckoutStatus.REJECTED.value
    approval.status = ReviewStatus.REJECTED.value
    approval.decided_at = now_utc()
    audit(
        db,
        WALLET_COMPONENT,
        "checkout.rejected",
        "success",
        trace_for_checkout(db, checkout),
        {"reason": reason},
    )
    db.commit()
    return {"checkout_id": checkout.id, "status": CheckoutStatus.REJECTED.value}


def list_mandates(db: Session) -> list[dict]:
    """Return both legacy mandates and review mandates, newest first."""
    rows = [(timestamp(row.created_at), mandate_view(db, row)) for row in db.scalars(select(Mandate))]
    rows.extend(
        (timestamp(review.created_at), mandate)
        for review in db.scalars(select(WalletReview))
        for mandate in mandate_projections(review)
    )
    return [view for _, view in sorted(rows, key=lambda item: item[0], reverse=True)]


def _review_claims(checkout_id: str, checkout_jwt: str) -> CheckoutClaims:
    # Verify the Merchant's signature and the checkout identifier before using any claims.
    claims = require_checkout_claims(checkout_jwt)
    if claims is None or claims.checkout_id != checkout_id:
        raise WalletError(
            HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_checkout_jwt", "Checkout evidence could not be verified"
        )
    return claims


def create_review(
    db: Session,
    checkout_id: str,
    checkout_jwt: str,
    session_id: str,
    mandate_content: dict,
    trace: str,
    cart_id: str,
) -> tuple[WalletReview, bool]:
    """Validate signed checkout evidence and return the saved review and whether it was created.

    Raise WalletError when the signature, expiry, terms or existing workflow binding conflict.
    """
    claims = _review_claims(checkout_id, checkout_jwt)
    if datetime.fromisoformat(claims.expires_at) <= now_utc():
        raise WalletError(HTTPStatus.CONFLICT, CHECKOUT_EXPIRED, "Checkout has expired")

    # Both proposed mandates must carry the exact terms signed by the Merchant.
    checkout_hash = digest(claims.model_dump())
    evidence = {
        "checkout_id": claims.checkout_id,
        "checkout_hash": checkout_hash,
        "currency": claims.currency,
    }
    expected = {
        "checkout": {**evidence, "total": claims.total},
        "payment": {**evidence, "merchant_id": claims.merchant_id, "amount": claims.total},
    }
    if mandate_content != expected:
        raise WalletError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "review_binding_mismatch",
            "Mandate content differs from signed checkout terms",
        )
    prior_review = db.scalar(
        select(WalletReview).where(WalletReview.checkout_id == checkout_id).with_for_update()
    )
    if prior_review:
        if (
            prior_review.trace_id,
            prior_review.session_id,
            prior_review.checkout_hash,
            prior_review.cart_id,
        ) != (
            trace,
            session_id,
            checkout_hash,
            cart_id,
        ):
            raise WalletError(
                HTTPStatus.CONFLICT, "review_conflict", "Checkout is already linked to a different review"
            )
        return prior_review, False

    review = WalletReview(
        id=uid("review"),
        checkout_id=checkout_id,
        cart_id=cart_id,
        session_id=session_id,
        trace_id=trace,
        checkout_hash=checkout_hash,
        checkout_jwt=checkout_jwt,
        mandate_content=expected,
    )
    db.add(review)
    db.flush()
    audit(
        db,
        WALLET_COMPONENT,
        "checkout.review.requested",
        ReviewStatus.PENDING.value,
        trace,
        {"checkout_id": review.checkout_id},
    )
    return review, True


def load_shopping_session(db: Session, session_id: str) -> ShoppingSession:
    """Lock a Shopping session by ID or raise the existing session-not-found domain error."""
    with _component_errors():
        return shopping.get_session(db, session_id, lock=True)


def open_review(
    db: Session,
    shopping_session: ShoppingSession,
    checkout_id: str,
    checkout_jwt: str,
    mandate_content: dict,
    trace: str,
) -> dict:
    """Bind the signed checkout to this session and return the Wallet review ID.

    Raise WalletError if its evidence cannot be verified or the checkout needs a fresh review.
    """
    # Authenticate the checkout evidence before looking up its Merchant snapshot.
    claims = _review_claims(checkout_id, checkout_jwt)
    with _component_errors():
        snapshot, cart = locked_snapshot(db, checkout_id)
    if cart.session_id != shopping_session.id or snapshot.checkout_hash != digest(claims.model_dump()):
        raise WalletError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "review_binding_mismatch",
            "Checkout does not belong to this shopping session",
        )
    review, created = create_review(
        db,
        checkout_id,
        checkout_jwt,
        shopping_session.id,
        mandate_content,
        trace,
        cart.id,
    )
    if created:
        if snapshot.status != CheckoutStatus.PENDING_APPROVAL:
            raise WalletError(HTTPStatus.CONFLICT, CHECKOUT_TERMS_CHANGED, "Start a fresh checkout review")
        with _component_errors():
            shopping.record_handoff(db, shopping_session, snapshot.id)
    return {"review_id": review.id}


def needs_fresh_review(db: Session, checkout_id: str) -> bool:
    """Return whether a replacement review is needed after expiry or rejection."""
    review = db.scalar(select(WalletReview).where(WalletReview.checkout_id == checkout_id))
    return bool(
        review
        and (
            review.status in {ReviewStatus.REJECTED, ReviewStatus.EXPIRED}
            or review.mandate_verification == ReviewStatus.REJECTED
        )
    )


def review_projection(db: Session, review: WalletReview) -> dict:
    """Render a saved review and its checkout, item, and budget details for the Wallet UI."""
    claims = require_checkout_claims(review.checkout_jwt)
    evidence = review.mandate_content
    snapshot = db.get(CheckoutSnapshot, review.checkout_id)
    session = db.get(ShoppingSession, review.session_id)
    items = []
    for item in snapshot.items if snapshot else []:
        product_id = item["product_id"]
        product = db.get(Product, product_id)
        items.append(
            {
                "product_id": product_id,
                "name": product.name if product else product_id,
                "quantity": item["quantity"],
                "unit_price": item["unit_price"],
            }
        )
    return {
        "id": review.checkout_id,
        "review_id": review.id,
        "cart_id": review.cart_id,
        "trace_id": review.trace_id,
        "merchant_id": evidence["payment"]["merchant_id"],
        "total": evidence["checkout"]["total"],
        "currency": evidence["checkout"]["currency"],
        "status": CheckoutStatus.PENDING_APPROVAL.value
        if review.status == ReviewStatus.PENDING
        else review.status,
        "expires_at": claims.expires_at if claims else None,
        "checkout_hash": review.checkout_hash,
        "merchant_evidence": "Merchant-signed Checkout JWT",
        "approval_status": review.status,
        "items": items,
        "budget": money(session.budget) if session else None,
    }


def mandate_projections(review: WalletReview) -> list[dict]:
    """Return the review's signed mandates and identify a payment mandate already consumed."""
    consumed = bool(
        review.payment_result and review.payment_result["outcome"] == AuthorizationStatus.APPROVED
    )
    return [
        {
            "id": item["id"],
            "type": item["type"],
            "checkout_id": review.checkout_id,
            "status": CONSUMED if consumed and item["type"] == MandateType.PAYMENT else USER_AUTHORIZED,
            "payload_hash": item["payload_hash"],
            "signer_role": item["signer_role"],
            "key_id": item["key_id"],
        }
        for item in review.signed_mandates
    ]


def approval_response(review: WalletReview, replayed: bool) -> dict:
    """Return an approval outcome with verification, payment and any settled order."""
    response = {
        "checkout_id": review.checkout_id,
        "status": review.status,
        "replayed": replayed,
        "mandate_verification": review.mandate_verification,
        "payment_outcome": review.payment_result["outcome"] if review.payment_result else NOT_SUBMITTED,
        "mandates": mandate_projections(review),
    }
    if review.merchant_result:
        response["order"] = review.merchant_result
    return response


def lock_review(db: Session, review_id: str) -> tuple[WalletReview | None, ShoppingSession | None]:
    """Lock the session then the review, or return a pair of None values for a legacy ID."""
    review = db.get(WalletReview, review_id)
    if review is None:
        return None, None
    # Lock the session first to match the order used when Shopping creates the review.
    shopping_session = load_shopping_session(db, review.session_id)
    db.refresh(review, with_for_update=True)
    return review, shopping_session


def lock_payment_review(db: Session, checkout_id: str) -> tuple[WalletReview, ShoppingSession]:
    """Find and lock the modern review by checkout ID, or raise WalletError when it is missing."""
    review_id = db.scalar(select(WalletReview.id).where(WalletReview.checkout_id == checkout_id))
    if review_id is not None:
        review, shopping_session = lock_review(db, review_id)
        if review is not None and shopping_session is not None:
            return review, shopping_session
    raise WalletError(HTTPStatus.NOT_FOUND, "review_not_found", "Wallet review not found")


def forward_result(
    db: Session, review: WalletReview, shopping_session: ShoppingSession, payment_evidence: dict
) -> dict:
    """Forward matching Bank evidence to the Merchant and return its result, replaying saved results.

    Raise WalletError for invalid evidence, conflicting replay evidence or a review mismatch.
    """
    try:
        result = PaymentResult.model_validate(payment_evidence)
    except ValidationError as exc:
        logger.debug("Wallet received invalid payment evidence (invalid_input).")
        raise WalletError(
            HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_input", "Request does not match the API contract"
        ) from exc

    evidence = result.model_dump(exclude_none=True)
    if review.payment_result and review.payment_result != evidence:
        raise WalletError(
            HTTPStatus.CONFLICT, "payment_evidence_conflict", "Review already has different payment evidence"
        )
    if review.merchant_result:
        return {**review.merchant_result, "replayed": True}
    expected = review.mandate_content["payment"]
    if (
        review.status != ReviewStatus.APPROVED
        or review.mandate_verification != MANDATE_ACCEPTED
        or (result.checkout_id, result.checkout_hash, result.amount, result.currency)
        != (review.checkout_id, review.checkout_hash, expected["amount"], expected["currency"])
    ):
        raise WalletError(
            HTTPStatus.CONFLICT,
            "payment_binding_mismatch",
            "Payment does not match the verified Wallet review",
        )

    with _component_errors():
        forwarded = settle_payment(db, result, review.trace_id)
    review.payment_result = evidence
    review.merchant_result = forwarded
    shopping.payment_outcome(db, shopping_session, forwarded)
    audit(
        db,
        WALLET_COMPONENT,
        "payment.result.forwarded",
        "success",
        review.trace_id,
        {"checkout_id": review.checkout_id, "merchant_status": forwarded["status"]},
        result.transaction_id,
    )
    return forwarded


def issue_review_mandates(mandate_content: dict, account_id: str, expires_at: str) -> tuple[dict, dict]:
    """Return the signed checkout and payment envelopes for approved terms and the receiving account."""
    # HMAC authenticates the exact terms. The payment payload also binds to the checkout mandate ID.
    checkout = signed_mandate(
        uid("mandate"),
        MandateType.CHECKOUT.value,
        {
            **mandate_content["checkout"],
            "decision": ReviewStatus.APPROVED.value,
            "expires_at": expires_at,
        },
    )
    payment = signed_mandate(
        uid("mandate"),
        MandateType.PAYMENT.value,
        {
            **mandate_content["payment"],
            "checkout_mandate_id": checkout["id"],
            "account_id": account_id,
            "expires_at": expires_at,
        },
    )
    return checkout, payment


def approve_review(
    db: Session,
    review: WalletReview,
    shopping_session: ShoppingSession,
    credential_id: str,
    *,
    clock: Callable[[], datetime] = now_utc,
) -> dict:
    """Approve the exact review terms and return the resulting verification, payment and order state.

    Raise WalletError for a conflicting decision, invalid credential, expired evidence or changed terms.
    """
    if review.status == ReviewStatus.APPROVED:
        if review.credential_id != credential_id:
            raise WalletError(
                HTTPStatus.CONFLICT, "decision_conflict", "Review was approved using a different credential"
            )
        return approval_response(review, True)
    if review.status == ReviewStatus.REJECTED:
        raise WalletError(HTTPStatus.CONFLICT, "decision_conflict", "A rejected review cannot be approved")
    credential = db.get(MockCredential, credential_id)
    if not credential or not credential.active or credential.owner_id != shopping_session.shopper_id:
        raise WalletError(
            HTTPStatus.NOT_FOUND,
            "credential_not_found",
            "Active approval credential not found for this shopper",
        )

    claims = require_checkout_claims(review.checkout_jwt)
    if (
        claims is None
        or digest(claims.model_dump()) != review.checkout_hash
        or datetime.fromisoformat(claims.expires_at) <= clock()
    ):
        if review.status != ReviewStatus.EXPIRED:
            review.status = ReviewStatus.EXPIRED.value
            audit(
                db,
                WALLET_COMPONENT,
                "checkout.approval",
                "failure",
                review.trace_id,
                {"checkout_id": review.checkout_id, "reason": CHECKOUT_EXPIRED},
            )
        raise WalletError(
            HTTPStatus.CONFLICT, CHECKOUT_EXPIRED, "Checkout evidence expired or is no longer valid"
        )
    with _component_errors():
        terms_current = review_terms_current(db, review.checkout_id, review.trace_id)
    if not terms_current:
        # Record the rejected terms and require a fresh review before signing anything.
        review.status = ReviewStatus.REJECTED.value
        with _component_errors():
            shopping.handle_mandates(
                db, shopping_session, review.checkout_id, ReviewStatus.REJECTED.value, None
            )
        audit(
            db,
            WALLET_COMPONENT,
            "checkout.approval",
            "failure",
            review.trace_id,
            {"checkout_id": review.checkout_id, "reason": CHECKOUT_TERMS_CHANGED},
        )
        raise WalletError(
            HTTPStatus.CONFLICT, CHECKOUT_TERMS_CHANGED, "Checkout terms have changed. Request a fresh review"
        )

    account_id = os.getenv("DEMO_WALLET_ACCOUNT_ID", DEFAULT_ACCOUNT_ID)
    checkout, payment = issue_review_mandates(review.mandate_content, account_id, claims.expires_at)
    review.signed_mandates = [checkout, payment]
    review.credential_id, review.status = credential.id, ReviewStatus.APPROVED.value
    audit(
        db,
        WALLET_COMPONENT,
        "checkout.approved",
        "success",
        review.trace_id,
        {"checkout_id": review.checkout_id},
    )
    with _component_errors():
        decision = shopping.handle_mandates(
            db,
            shopping_session,
            review.checkout_id,
            ReviewStatus.APPROVED.value,
            checkout,
        )
    review.mandate_verification = decision["result"]
    if decision["accepted"]:
        with _component_errors():
            result = authorize(
                db,
                BankRequest(
                    payment_mandate=payment, account_id=account_id, idempotency_key=f"authorize-{review.id}"
                ),
                review.trace_id,
            )
        forward_result(db, review, shopping_session, result)
    return approval_response(review, False)


def reject_review(db: Session, review: WalletReview, shopping_session: ShoppingSession, reason: str) -> dict:
    """Reject a review once and return its status, or raise WalletError if already approved."""
    if review.status == ReviewStatus.APPROVED:
        raise WalletError(HTTPStatus.CONFLICT, "decision_conflict", "An approved review cannot be rejected")
    if review.status != ReviewStatus.REJECTED:
        review.status = ReviewStatus.REJECTED.value
        with _component_errors():
            shopping.handle_mandates(
                db, shopping_session, review.checkout_id, ReviewStatus.REJECTED.value, None
            )
            withdraw_checkout(db, review.checkout_id, review.trace_id, reason)
        audit(
            db,
            WALLET_COMPONENT,
            "checkout.rejected",
            ReviewStatus.REJECTED.value,
            review.trace_id,
            {"checkout_id": review.checkout_id, "reason": reason},
        )
    return {"checkout_id": review.checkout_id, "status": ReviewStatus.REJECTED.value}
