import base64
import binascii
import hashlib
import hmac
import json
import os

from pydantic import ValidationError

from .contracts import CheckoutClaims, SignedEnvelope


MERCHANT_SIGNING_SECRET = os.getenv("MERCHANT_SIGNING_SECRET", "demo-merchant-secret-change-me")
TRUSTED_SURFACE_SIGNING_SECRET = os.getenv("TRUSTED_SURFACE_SIGNING_SECRET", "demo-trusted-surface-secret-change-me")
TRUSTED_SURFACE_KEY_ID = os.getenv("TRUSTED_SURFACE_KEY_ID", "trusted-surface-demo-key")
MERCHANT_KEY_ID = os.getenv("MERCHANT_KEY_ID", "merchant-demo-key")
SIGNER_ROLE = "TrustedSurface(UserAuthorized)"


def canonical_json(payload: dict) -> str:
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def digest(payload: dict) -> str:
    return hashlib.sha256(canonical_json(payload).encode()).hexdigest()


def sign(payload: dict, secret: str) -> str:
    return hmac.new(secret.encode(), canonical_json(payload).encode(), hashlib.sha256).hexdigest()


def create_checkout_jwt(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT", "kid": MERCHANT_KEY_ID}
    encode = lambda value: base64.urlsafe_b64encode(canonical_json(value).encode()).decode().rstrip("=")
    signing_input = f"{encode(header)}.{encode(payload)}"
    signature = base64.urlsafe_b64encode(
        hmac.new(MERCHANT_SIGNING_SECRET.encode(), signing_input.encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    return f"{signing_input}.{signature}"


def verify_signature(payload: dict, value: str) -> bool:
    return hmac.compare_digest(sign(payload, TRUSTED_SURFACE_SIGNING_SECRET).encode(), value.encode())


def require_checkout_claims(token: str) -> CheckoutClaims | None:
    def decode(segment: str):
        return base64.b64decode(segment + "=" * (-len(segment) % 4), altchars=b"-_", validate=True)

    try:
        header, claims, signature = token.split(".")
        metadata = json.loads(decode(header))
        if not isinstance(metadata, dict) or metadata.get("alg") != "HS256" or metadata.get("kid") != MERCHANT_KEY_ID:
            return None
        expected = hmac.digest(MERCHANT_SIGNING_SECRET.encode(), f"{header}.{claims}".encode("ascii"), "sha256")
        if not hmac.compare_digest(expected, decode(signature)):
            return None
        raw = json.loads(decode(claims))
        result = CheckoutClaims.model_validate(raw)
        return result if raw == result.model_dump() else None
    except (ValueError, TypeError, binascii.Error, ValidationError):
        return None


def signed_mandate(identifier: str, kind: str, payload: dict) -> dict:
    return {
        "id": identifier, "type": kind, "payload": payload, "payload_hash": digest(payload),
        "signature": sign(payload, TRUSTED_SURFACE_SIGNING_SECRET),
        "key_id": TRUSTED_SURFACE_KEY_ID, "signer_role": SIGNER_ROLE,
    }


def verify_envelope(envelope: SignedEnvelope) -> bool:
    payload = envelope.model_dump()["payload"]
    return (
        envelope.key_id == TRUSTED_SURFACE_KEY_ID
        and envelope.signer_role == SIGNER_ROLE
        and hmac.compare_digest(envelope.payload_hash, digest(payload))
        and verify_signature(payload, envelope.signature)
    )
