"""Expose authenticated Audit queries, health checks, and demo administration."""

from contextlib import contextmanager
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from ..database import get_db, write_db
from ..observability import EVENTS, PROBE_TIMEOUT, probe
from ..schemas import AuditSubmission
from ..services import audit_service
from ..transport import admin_access, audit_access, fail, service_access
from ..transport import trace_id as request_trace_id

router = APIRouter()
ReadSession = Annotated[Session, Depends(get_db)]
WriteSession = Annotated[Session, Depends(write_db)]
AuditCaller = Annotated[str, service_access(*EVENTS)]


@contextmanager
def _audit_errors():
    """Translate expected service failures to the shared HTTP error shape."""
    try:
        yield
    except audit_service.AuditError as exc:
        fail(exc.status_code, exc.code, exc.detail)


@router.post("/api/audit/events", status_code=HTTPStatus.ACCEPTED)
def submit_audit_event(
    body: AuditSubmission,
    request: Request,
    db: WriteSession,
    caller: AuditCaller,
):
    """Accept a caller's event and trace header, or return 403 or 422 when they conflict or are invalid."""
    with _audit_errors():
        return audit_service.record_event(
            db,
            caller=caller,
            component=body.component,
            event_type=body.event_type,
            outcome=body.outcome,
            trace_id=body.trace_id,
            header_trace_id=request_trace_id(request) if request.state.trace_supplied else None,
            details=body.details,
            transaction_id=body.transaction_id,
        )


@router.get("/api/audit/events", dependencies=[Depends(audit_access)])
def list_audit_events(
    db: ReadSession,
    trace_id: str | None = None,
    transaction_id: str | None = None,
    component: str | None = None,
    outcome: str | None = None,
    limit: int = Query(
        audit_service.DEFAULT_EVENT_LIMIT, ge=audit_service.MIN_EVENT_LIMIT, le=audit_service.MAX_EVENT_LIMIT
    ),
):
    """Return events newest first, optionally filtered by trace, transaction, component, or outcome.

    Return 422 for invalid filters or a limit outside the allowed range.
    """
    with _audit_errors():
        return audit_service.list_events(
            db,
            trace_id=trace_id,
            transaction_id=transaction_id,
            component=component,
            outcome=outcome,
            limit=limit,
        )


@router.get("/api/health", include_in_schema=False, dependencies=[Depends(audit_access)])
@router.get("/api/audit/health", dependencies=[Depends(audit_access)])
async def all_health():
    """Return each component's health, owner, and response time for an authorized caller."""
    return await audit_service.health_summary(probe, PROBE_TIMEOUT)


@router.get("/api/shopping/health", dependencies=[service_access(audit_service.AUDIT_COMPONENT)])
def shopping_health():
    """Return Shopping Agent health to the authenticated Audit service."""
    return audit_service.component_health("shopping-agent")


@router.get("/api/merchant/health", dependencies=[service_access(audit_service.AUDIT_COMPONENT)])
def merchant_health():
    """Return Merchant health to the authenticated Audit service."""
    return audit_service.component_health("merchant")


@router.get("/api/wallet/health", dependencies=[service_access(audit_service.AUDIT_COMPONENT)])
def wallet_health():
    """Return Secure Wallet health to the authenticated Audit service."""
    return audit_service.component_health("secure-wallet")


@router.get("/api/bank/health", dependencies=[service_access(audit_service.AUDIT_COMPONENT)])
def bank_health():
    """Return Mock Bank health to the authenticated Audit service."""
    return audit_service.component_health("mock-bank")


@router.get("/api/audit/health/self", dependencies=[service_access(audit_service.AUDIT_COMPONENT)])
def audit_health():
    """Return Audit database health to the authenticated Audit service."""
    return audit_service.component_health(audit_service.AUDIT_COMPONENT)


@router.get(
    "/api/{component}/health",
    include_in_schema=False,
    dependencies=[service_access(audit_service.AUDIT_COMPONENT)],
)
def component_health(component: str):
    """Return health for the named component, or 404 if the component is unknown."""
    with _audit_errors():
        return audit_service.component_health(component)


# The shared admin dependency checks the request token before demo data can be changed.
@router.post("/api/admin/reset/{component}", dependencies=[Depends(admin_access)])
def reset_component(component: str, request: Request, db: WriteSession):
    """Reset the named component and report the cascade, or return 404 for an unknown component."""
    with _audit_errors():
        return audit_service.reset_component(db, component, request_trace_id(request))


@router.post("/api/admin/prepare/{component}", dependencies=[Depends(admin_access)])
def prepare_component_data(component: str, request: Request, db: WriteSession):
    """Seed data for the named component and report readiness, or return 404 if unknown."""
    with _audit_errors():
        return audit_service.prepare_component_data(db, component, request_trace_id(request))


@router.post("/api/admin/reset-all", dependencies=[Depends(admin_access)])
def reset_all(request: Request, db: WriteSession):
    """Restore the demo fixtures for the request's trace and return the active reset scenario."""
    return audit_service.reset_all(db, request_trace_id(request))


@router.post("/api/admin/scenarios/{code}", dependencies=[Depends(admin_access)])
def prepare_scenario(code: str, request: Request, db: WriteSession):
    """Load the requested scenario code, returning its label or 404 if unavailable."""
    with _audit_errors():
        return audit_service.prepare_scenario(db, code, request_trace_id(request))
