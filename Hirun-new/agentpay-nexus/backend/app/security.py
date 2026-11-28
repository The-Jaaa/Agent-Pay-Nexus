import base64
import hashlib
import hmac
import json
import os


MERCHANT_SIGNING_SECRET = os.getenv("MERCHANT_SIGNING_SECRET", "demo-merchant-secret-change-me")
TRUSTED_SURFACE_SIGNING_SECRET = os.getenv("TRUSTED_SURFACE_SIGNING_SECRET", "demo-trusted-surface-secret-change-me")
TRUSTED_SURFACE_KEY_ID = os.getenv("TRUSTED_SURFACE_KEY_ID", "trusted-surface-demo-key")


def canonical_json(payload: dict) -> str:
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def digest(payload: dict) -> str:
    return hashlib.sha256(canonical_json(payload).encode()).hexdigest()


def sign(payload: dict, secret: str) -> str:
    return hmac.new(secret.encode(), canonical_json(payload).encode(), hashlib.sha256).hexdigest()


def create_checkout_jwt(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT", "kid": "merchant-demo-key"}
    encode = lambda value: base64.urlsafe_b64encode(canonical_json(value).encode()).decode().rstrip("=")
    signing_input = f"{encode(header)}.{encode(payload)}"
    signature = base64.urlsafe_b64encode(
        hmac.new(MERCHANT_SIGNING_SECRET.encode(), signing_input.encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    return f"{signing_input}.{signature}"


def verify_signature(payload: dict, value: str) -> bool:
    return hmac.compare_digest(sign(payload, TRUSTED_SURFACE_SIGNING_SECRET), value)


def decode_checkout_jwt(token: str) -> dict | None:
    """Verify the merchant HMAC signature and return the JWT payload, or None if invalid."""
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except (AttributeError, ValueError):
        return None
    expected = base64.urlsafe_b64encode(
        hmac.new(MERCHANT_SIGNING_SECRET.encode(), f"{header_b64}.{payload_b64}".encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    if not hmac.compare_digest(expected, signature_b64):
        return None
    padded = payload_b64 + "=" * (-len(payload_b64) % 4)
    try:
        return json.loads(base64.urlsafe_b64decode(padded))
    except (ValueError, json.JSONDecodeError):
        return None
