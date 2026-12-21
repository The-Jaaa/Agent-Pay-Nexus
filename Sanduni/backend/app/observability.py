"""Define the shared audit vocabulary, health probes, and sensitive-data redaction."""

import os
import re
from time import perf_counter

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from .constants import AuthorizationStatus, ReviewStatus
from .database import SessionLocal
from .models import Account, AuditEvent, Product, ShoppingSession, WalletReview

EVENTS = {
    "shopping-agent": {
        "shopping.session.created",
        "shopping.request.clarification_requested",
        "shopping.catalogue.searched",
        "agent.identity.verified",
    },
    "merchant": {
        "cart.created",
        "cart.updated",
        "cart.item.rejected",
        "checkout.creation",
        "checkout.jwt.created",
        "checkout.mandate.verified",
        "order.completion",
        "order.completed",
    },
    "secure-wallet": {
        "checkout.review.requested",
        "checkout.approval",
        "checkout.approved",
        "checkout.rejected",
        "payment.result.forwarded",
    },
    "mock-bank": {"payment.authorization", "payment.idempotency_conflict", "payment.result.replayed"},
    "audit": {"admin.reset", "admin.prepare", "admin.scenario.prepared", "demo.fixture.prepared"},
}
OUTCOMES = {
    "success",
    "failure",
    AuthorizationStatus.APPROVED.value,
    AuthorizationStatus.DECLINED.value,
    AuthorizationStatus.REJECTED.value,
    ReviewStatus.PENDING.value,
}

MODULE_PROBES = {
    "shopping-agent": (ShoppingSession, "Jayalath J.H.P.H.K."),
    "merchant": (Product, "Dahamsa WKMS"),
    "secure-wallet": (WalletReview, "Seneviratne MVTP"),
    "mock-bank": (Account, "Kamburawala K.K.D.S.V."),
    "audit": (AuditEvent, "Udeshika P S"),
}
PROBE_TIMEOUT = 0.5
JWT = re.compile(r"eyJ[\w-]+\.[\w-]+\.[\w-]+", re.ASCII)
SECRET_SETTINGS = (
    "ADMIN_TOKEN",
    "MERCHANT_SIGNING_SECRET",
    "TRUSTED_SURFACE_SIGNING_SECRET",
    "SHOPPING_SERVICE_TOKEN",
    "MERCHANT_SERVICE_TOKEN",
    "WALLET_SERVICE_TOKEN",
    "BANK_SERVICE_TOKEN",
    "AUDIT_SERVICE_TOKEN",
    "GEMINI_API_KEY",
    "GEMINI_GATEWAY_API_KEY",
    "AMP_AGENT_API_KEY",
    "AGENTID_CLIENT_SECRET",
    "AGENTID_CLIENT_ID",
)


def probe(component: str) -> dict:
    """Check a known component's database model and return status and response time."""
    model, _owner = MODULE_PROBES[component]
    started = perf_counter()
    try:
        with SessionLocal() as db:
            db.scalar(select(model.id).limit(1))
        status = "healthy"
    except SQLAlchemyError:
        status = "degraded"
    return {"status": status, "response_time_ms": round((perf_counter() - started) * 1000)}


def component_status(component: str) -> dict:
    """Return a component's name and current database-probe status."""
    return {"component": component, "status": probe(component)["status"]}


def redact(value):
    """Recursively remove private fields and redact known credential strings from a value."""
    if isinstance(value, dict):
        private = (
            "secret",
            "password",
            "signature",
            "token",
            "credential",
            "jwt",
            "privatekey",
            "signedmandate",
            "apikey",
        )
        return {
            key: redact(item)
            for key, item in value.items()
            if not any(part in key.lower().replace("_", "").replace("-", "") for part in private)
            and key.lower() not in {"payment_mandate", "checkout_mandate", "payload"}
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        value = JWT.sub("[redacted]", value)
        configured = (os.getenv(setting, "") for setting in SECRET_SETTINGS)
        secrets = sorted((secret for secret in configured if len(secret) >= 8), key=len, reverse=True)
        if secrets:
            pattern = "|".join(re.escape(secret) for secret in secrets)
            value = re.sub(pattern, "[redacted]", value, flags=re.IGNORECASE)
    return value
