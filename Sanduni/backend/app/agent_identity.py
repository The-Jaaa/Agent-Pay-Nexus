"""Verify AgentID bearer tokens and report only safe authentication reasons."""

import logging
import os
from dataclasses import dataclass
from functools import lru_cache
from secrets import compare_digest
from time import monotonic

import jwt
from fastapi import Request

logger = logging.getLogger(__name__)
ALGORITHMS = ("RS256", "RS384", "RS512", "ES256", "PS256")
MAX_TOKEN_LENGTH = 8192
JWKS_LIFESPAN = 300
JWKS_CACHE_SIZE = 8
JWKS_TIMEOUT_SECONDS = 3
JWT_LEEWAY_SECONDS = 30
BEARER_SCHEME = "bearer"
OFF_MODE = "off"
OPTIONAL_MODE = "optional"
REQUIRED_MODE = "required"
BEARER_FIELD_COUNT = 2


@dataclass(frozen=True)
class AgentIDSettings:
    """Configuration needed to verify the issuer, audience and client binding."""

    mode: str
    issuer: str
    jwks_url: str
    client_id: str
    audience: str
    valid_mode: bool = True

    @property
    def configured(self) -> bool:
        """Return whether the mode and required verification settings are present."""
        return self.valid_mode and bool(self.issuer and self.jwks_url and self.client_id)


def settings() -> AgentIDSettings:
    """Load AgentID settings and select required mode for an unrecognized value."""
    mode = os.getenv("AGENTID_MODE", "").strip().lower() or OFF_MODE
    valid_mode = mode in (OFF_MODE, OPTIONAL_MODE, REQUIRED_MODE)
    return AgentIDSettings(
        mode if valid_mode else REQUIRED_MODE,
        os.getenv("AGENTID_ISSUER", "").strip(),
        os.getenv("AGENTID_JWKS_URL", "").strip(),
        os.getenv("AGENTID_CLIENT_ID", "").strip(),
        os.getenv("AGENTID_AUDIENCE", "").strip(),
        valid_mode,
    )


def warn_if_incomplete() -> None:
    """Warn when AgentID is enabled without enough information to verify tokens."""
    config = settings()
    if config.mode != OFF_MODE and not config.configured:
        logger.warning("AgentID configuration incomplete; bearer tokens will be refused.")


@lru_cache(maxsize=JWKS_CACHE_SIZE)
def _jwks_client(url: str, cache_period: int) -> jwt.PyJWKClient:
    # Renew the client as well as its JWK set so individually cached keys also expire.
    return jwt.PyJWKClient(url, cache_keys=True, lifespan=JWKS_LIFESPAN, timeout=JWKS_TIMEOUT_SECONDS)


def _invalid(reason: str) -> bool:
    logger.warning(reason)
    return False


def verify_agentid_token(token: str) -> bool:
    """Check the token signature and claims, returning False and a safe reason on failure."""
    config = settings()
    if config.mode == OFF_MODE or not config.configured:
        return _invalid("agentid_unavailable")
    if not isinstance(token, str) or not token or len(token) > MAX_TOKEN_LENGTH:
        return _invalid("agentid_malformed")
    try:
        header = jwt.get_unverified_header(token)
    except (jwt.PyJWTError, TypeError, ValueError, RecursionError):
        return _invalid("agentid_malformed")
    algorithm = header.get("alg")
    if algorithm not in ALGORITHMS:
        return _invalid("agentid_bad_algorithm")
    key_id = header.get("kid")
    if not isinstance(key_id, str) or not key_id:
        return _invalid("agentid_malformed")
    try:
        key = _jwks_client(config.jwks_url, int(monotonic() // JWKS_LIFESPAN)).get_signing_key(key_id)
    except jwt.PyJWKClientConnectionError:
        return _invalid("agentid_unavailable")
    except jwt.PyJWKClientError:
        return _invalid("agentid_invalid_signature")
    except (jwt.PyJWTError, OSError, KeyError, TypeError, ValueError, RecursionError):
        return _invalid("agentid_unavailable")
    except Exception:
        # Refuse the token if key resolution fails unexpectedly in transport or crypto code.
        return _invalid("agentid_unavailable")
    # Verify signature and registered claims before reading any client identifier.
    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=ALGORITHMS,
            issuer=config.issuer,
            audience=config.audience or None,
            leeway=JWT_LEEWAY_SECONDS,
            options={"require": ["exp", "iat", "iss"], "verify_aud": bool(config.audience)},
        )
    except jwt.ExpiredSignatureError:
        return _invalid("agentid_expired")
    except jwt.InvalidSignatureError:
        return _invalid("agentid_invalid_signature")
    except jwt.InvalidIssuerError:
        return _invalid("agentid_wrong_issuer")
    except (jwt.PyJWTError, OverflowError, TypeError, ValueError, RecursionError):
        return _invalid("agentid_malformed")
    token_client_id = next((claims[name] for name in ("azp", "client_id", "sub") if name in claims), None)
    try:
        matched = isinstance(token_client_id, str) and compare_digest(
            token_client_id.encode(), config.client_id.encode()
        )
    except UnicodeError:
        matched = False
    if not matched:
        return _invalid("agentid_wrong_client")
    return True


def has_bearer_authorization(request: Request) -> bool:
    """Return whether any Authorization header claims to use the bearer scheme."""
    return any(
        value.split(None, 1)[0].lower() == BEARER_SCHEME
        for value in request.headers.getlist("Authorization")
        if value.split(None, 1)
    )


def bearer_token(request: Request) -> str | None:
    """Extract one bounded bearer token, returning None for duplicate or malformed headers."""
    values = request.headers.getlist("Authorization")
    if len(values) != 1:
        return None
    parts = values[0].split()
    if (
        len(parts) == BEARER_FIELD_COUNT
        and parts[0].lower() == BEARER_SCHEME
        and len(parts[1]) <= MAX_TOKEN_LENGTH
    ):
        return parts[1]
    return None
