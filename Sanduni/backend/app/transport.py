"""Enforce HTTP caller boundaries, trace correlation, and the API error contract."""

import os
import re
from secrets import compare_digest

from fastapi import Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from opentelemetry import trace
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import agent_identity
from .common import uid
from .errors import ServiceError

CALLER_TOKENS = {
    "shopping-agent": "SHOPPING_SERVICE_TOKEN",
    "merchant": "MERCHANT_SERVICE_TOKEN",
    "secure-wallet": "WALLET_SERVICE_TOKEN",
    "mock-bank": "BANK_SERVICE_TOKEN",
    "audit": "AUDIT_SERVICE_TOKEN",
}


def error_body(code: str, detail: str) -> dict[str, str]:
    """Build the existing two-field JSON body for a handled API error."""
    return {"detail": detail, "code": code}


def error_response(exc: ServiceError) -> JSONResponse:
    """Return a service error as a response, so the caller's transaction can still commit."""
    return JSONResponse(error_body(exc.code, exc.detail), status_code=exc.status_code)


def fail(status: int, code: str, detail: str):
    """Raise an HTTPException with the supplied status, error code, and detail."""
    raise HTTPException(status, detail=error_body(code, detail))


def error_payload(exc: StarletteHTTPException) -> dict:
    """Return an existing structured error or map its HTTP status to the standard body."""
    if isinstance(exc.detail, dict) and {"detail", "code"} <= exc.detail.keys():
        return exc.detail
    codes = {
        403: "forbidden",
        404: "not_found",
        405: "method_not_allowed",
        409: "conflict",
        422: "invalid_input",
    }
    return error_body(codes.get(exc.status_code, "request_failed"), str(exc.detail))


def install_transport(app):
    """Install trace middleware and handlers for HTTP and request-validation errors."""

    @app.middleware("http")
    async def correlate(request: Request, call_next):
        supplied = request.headers.get("X-Trace-Id")
        trace = (
            supplied if supplied and re.fullmatch(r"trace_[A-Za-z0-9_-]{1,34}", supplied) else uid("trace")
        )
        request.state.trace_id = trace
        request.state.trace_supplied = supplied is not None
        if supplied is not None and trace != supplied:
            response = JSONResponse(
                status_code=422, content=error_body("invalid_trace", "Invalid trace identifier")
            )
        else:
            response = await call_next(request)
        response.headers["X-Trace-Id"] = request.state.trace_id
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content=error_payload(exc), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _exc: RequestValidationError):
        return JSONResponse(
            status_code=422, content=error_body("invalid_input", "Request does not match the API contract")
        )


def trace_id(request: Request) -> str:
    """Return the correlation identifier assigned by the HTTP middleware."""
    return request.state.trace_id


def bind_trace(request: Request, expected: str):
    """Bind a workflow trace or raise HTTP 409 when a supplied trace conflicts."""
    if request.state.trace_supplied and request.state.trace_id != expected:
        fail(409, "trace_mismatch", "Trace does not match this workflow")
    request.state.trace_id = expected


def token_matches(supplied: str | None, expected: str | None) -> bool:
    """Compare nonempty supplied and expected credentials in constant time."""
    return bool(supplied and expected and compare_digest(supplied.encode(), expected.encode()))


def _service_token_caller(request: Request) -> str | None:
    caller = request.headers.get("X-AgentPay-Caller")
    env = CALLER_TOKENS.get(caller or "")
    if env and token_matches(request.headers.get("X-Service-Token"), os.getenv(env)):
        return caller
    return None


def _authenticated_caller(
    request: Request, config: agent_identity.AgentIDSettings
) -> tuple[str | None, str | None]:
    if config.mode != "off" and agent_identity.has_bearer_authorization(request):
        if agent_identity.verify_agentid_token(agent_identity.bearer_token(request) or ""):
            return "shopping-agent", "agentid"
        return None, None
    caller = _service_token_caller(request)
    if caller == "shopping-agent" and config.mode == "required":
        return None, None
    return (caller, "service_token") if caller else (None, None)


def permitted_caller(request: Request) -> str | None:
    """Return the authenticated module caller, or None if authentication failed."""
    return _authenticated_caller(request, agent_identity.settings())[0]


def service_access(*allowed: str):
    """Create a dependency permitting specified module callers or raising HTTP 403."""

    def authorize(request: Request):
        config = agent_identity.settings()
        caller, auth = _authenticated_caller(request, config)
        if caller not in allowed:
            if caller is None and config.mode == "required" and "shopping-agent" in allowed:
                if agent_identity.has_bearer_authorization(request):
                    fail(403, "agent_identity_invalid", "A valid AgentID bearer token is required")
                fail(403, "agent_identity_required", "An AgentID bearer token is required")
            fail(403, "forbidden_caller", "An authorized module caller is required")
        request.state.caller_auth = auth
        span = trace.get_current_span()
        if span.is_recording():
            span.set_attribute("agentpay.caller_auth", auth)
        return caller

    return Depends(authorize)


def admin_access(request: Request):
    """Require the configured demo administrator credential or raise HTTP 403."""
    if not token_matches(request.headers.get("X-Admin-Token"), os.getenv("ADMIN_TOKEN")):
        fail(403, "forbidden", "Authorized demo administrator required")


def audit_access(request: Request):
    """Allow the Audit service or an authenticated demo administrator."""
    if _service_token_caller(request) != "audit":
        admin_access(request)
