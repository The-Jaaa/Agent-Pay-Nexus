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


@dataclass(frozen=True)
class AgentIDSettings:
    mode: str
    issuer: str
    jwks_url: str
    client_id: str
    audience: str
    valid_mode: bool = True

    @property
    def configured(self) -> bool:
        return self.valid_mode and bool(self.issuer and self.jwks_url and self.client_id)


def settings() -> AgentIDSettings:
    mode = os.getenv("AGENTID_MODE", "").strip().lower() or "off"
    valid_mode = mode in ("off", "optional", "required")
    return AgentIDSettings(
        mode if valid_mode else "required",
        os.getenv("AGENTID_ISSUER", "").strip(),
        os.getenv("AGENTID_JWKS_URL", "").strip(),
        os.getenv("AGENTID_CLIENT_ID", "").strip(),
        os.getenv("AGENTID_AUDIENCE", "").strip(),
        valid_mode,
    )


def warn_if_incomplete():
    config = settings()
    if config.mode != "off" and not config.configured:
        logger.warning("AgentID configuration incomplete; bearer tokens will be refused.")


@lru_cache(maxsize=8)
def _jwks_client(url: str, cache_period: int) -> jwt.PyJWKClient:
    # Renew the client as well as its JWK set so individually cached keys also expire.
    return jwt.PyJWKClient(url, cache_keys=True, lifespan=JWKS_LIFESPAN, timeout=3)


def _invalid(reason: str) -> bool:
    logger.warning(reason)
    return False


def verify_agentid_token(token: str) -> bool:
    config = settings()
    if config.mode == "off" or not config.configured:
        return _invalid("agentid_unavailable")
    if not isinstance(token, str) or not token or len(token) > MAX_TOKEN_LENGTH:
        return _invalid("agentid_malformed")
    try:
        header = jwt.get_unverified_header(token)
    except Exception:
        return _invalid("agentid_malformed")
    algorithm = header.get("alg")
    if algorithm not in ALGORITHMS:
        return _invalid("agentid_bad_algorithm")
    kid = header.get("kid")
    if not isinstance(kid, str) or not kid:
        return _invalid("agentid_malformed")
    try:
        key = _jwks_client(config.jwks_url, int(monotonic() // JWKS_LIFESPAN)).get_signing_key(kid)
    except jwt.PyJWKClientConnectionError:
        return _invalid("agentid_unavailable")
    except jwt.PyJWKClientError:
        return _invalid("agentid_invalid_signature")
    except Exception:
        return _invalid("agentid_unavailable")
    try:
        claims = jwt.decode(
            token, key, algorithms=ALGORITHMS, issuer=config.issuer,
            audience=config.audience or None, leeway=30,
            options={"require": ["exp", "iat", "iss"], "verify_aud": bool(config.audience)},
        )
    except jwt.ExpiredSignatureError:
        return _invalid("agentid_expired")
    except jwt.InvalidSignatureError:
        return _invalid("agentid_invalid_signature")
    except jwt.InvalidIssuerError:
        return _invalid("agentid_wrong_issuer")
    except Exception:
        return _invalid("agentid_malformed")
    client = next((claims[name] for name in ("azp", "client_id", "sub") if name in claims), None)
    try:
        matched = isinstance(client, str) and compare_digest(client.encode(), config.client_id.encode())
    except UnicodeError:
        matched = False
    if not matched:
        return _invalid("agentid_wrong_client")
    return True


def has_bearer_authorization(request: Request) -> bool:
    return any(
        value.split(None, 1)[0].lower() == "bearer"
        for value in request.headers.getlist("Authorization") if value.split(None, 1)
    )


def bearer_token(request: Request) -> str | None:
    values = request.headers.getlist("Authorization")
    if len(values) != 1:
        return None
    parts = values[0].split()
    if len(parts) == 2 and parts[0].lower() == "bearer" and len(parts[1]) <= MAX_TOKEN_LENGTH:
        return parts[1]
    return None
