import os
import re
from secrets import compare_digest

from fastapi import Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .common import uid


CALLER_TOKENS = {
    "shopping-agent": "SHOPPING_SERVICE_TOKEN",
    "merchant": "MERCHANT_SERVICE_TOKEN",
    "secure-wallet": "WALLET_SERVICE_TOKEN",
    "mock-bank": "BANK_SERVICE_TOKEN",
    "audit": "AUDIT_SERVICE_TOKEN",
}


def fail(status: int, code: str, detail: str):
    raise HTTPException(status, detail={"code": code, "detail": detail})


def error_payload(exc: StarletteHTTPException) -> dict:
    if isinstance(exc.detail, dict) and {"detail", "code"} <= exc.detail.keys():
        return exc.detail
    codes = {403: "forbidden", 404: "not_found", 405: "method_not_allowed", 409: "conflict", 422: "invalid_input"}
    return {"detail": str(exc.detail), "code": codes.get(exc.status_code, "request_failed")}


def install_transport(app):
    @app.middleware("http")
    async def correlate(request: Request, call_next):
        supplied = request.headers.get("X-Trace-Id")
        trace = supplied if supplied and re.fullmatch(r"trace_[A-Za-z0-9_-]{1,34}", supplied) else uid("trace")
        request.state.trace_id = trace
        request.state.trace_supplied = supplied is not None
        if supplied is not None and trace != supplied:
            response = JSONResponse(status_code=422, content={"detail": "Invalid trace identifier", "code": "invalid_trace"})
        else:
            response = await call_next(request)
        response.headers["X-Trace-Id"] = request.state.trace_id
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content=error_payload(exc), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": "Request does not match the API contract", "code": "invalid_input"})


def trace_id(request: Request) -> str:
    return request.state.trace_id


def bind_trace(request: Request, expected: str):
    if request.state.trace_supplied and request.state.trace_id != expected:
        fail(409, "trace_mismatch", "Trace does not match this workflow")
    request.state.trace_id = expected


def token_matches(supplied: str | None, expected: str | None) -> bool:
    return bool(supplied and expected and compare_digest(supplied.encode(), expected.encode()))


def permitted_caller(request: Request) -> str | None:
    caller = request.headers.get("X-AgentPay-Caller")
    env = CALLER_TOKENS.get(caller or "")
    if env and token_matches(request.headers.get("X-Service-Token"), os.getenv(env)):
        return caller
    return None


def service_access(*allowed: str):
    def authorize(request: Request):
        caller = permitted_caller(request)
        if caller not in allowed:
            fail(403, "forbidden_caller", "An authorized module caller is required")
        return caller

    return Depends(authorize)


def admin_access(request: Request):
    if not token_matches(request.headers.get("X-Admin-Token"), os.getenv("ADMIN_TOKEN", "agentpay-demo-admin")):
        fail(403, "forbidden", "Authorized demo administrator required")


def audit_access(request: Request):
    if permitted_caller(request) != "audit":
        admin_access(request)
