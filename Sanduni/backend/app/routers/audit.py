import asyncio
import json
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..common import audit
from ..contracts import timestamp
from ..database import get_db, write_db
from ..demo_data import clear_all_component_data, seed
from ..models import Account, AuditEvent, Product
from ..observability import EVENTS, MODULE_PROBES, OUTCOMES, PROBE_TIMEOUT, component_status, probe
from ..schemas import AuditSubmission
from ..transport import admin_access, audit_access, fail, service_access, trace_id


router = APIRouter()


@router.post("/api/audit/events", status_code=202)
def submit_audit_event(body: AuditSubmission, request: Request, db: Session = Depends(write_db),
                       caller: str = service_access(*EVENTS)):
    if caller != body.component:
        fail(403, "forbidden_caller", "Audit component must match the authenticated caller")
    if not request.state.trace_supplied or trace_id(request) != body.trace_id:
        fail(422, "trace_mismatch", "Audit trace must match the X-Trace-Id header")
    if body.outcome not in OUTCOMES or body.event_type not in EVENTS[body.component]:
        fail(422, "invalid_audit_event", "Event type or outcome is not allowlisted for this component")
    audit(db, body.component, body.event_type, body.outcome, body.trace_id, body.details, body.transaction_id)
    return {"accepted": True}


@router.get("/api/audit/events", dependencies=[Depends(audit_access)])
def list_audit_events(trace_id: str | None = None, transaction_id: str | None = None, component: str | None = None, outcome: str | None = None, limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    stmt = select(AuditEvent)
    if trace_id:
        stmt = stmt.where(AuditEvent.trace_id == trace_id)
    if transaction_id:
        stmt = stmt.where(AuditEvent.transaction_id == transaction_id)
    if component:
        stmt = stmt.where(AuditEvent.component == component)
    if outcome:
        stmt = stmt.where(AuditEvent.outcome == outcome)
    rows = db.scalars(stmt.order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc()).limit(limit)).all()
    return [{"id": row.id, "trace_id": row.trace_id, "transaction_id": row.transaction_id, "component": row.component, "event_type": row.event_type, "outcome": row.outcome, "details": json.loads(row.details_json), "created_at": timestamp(row.created_at)} for row in rows]


@router.get("/api/health", include_in_schema=False, dependencies=[Depends(audit_access)])
@router.get("/api/audit/health", dependencies=[Depends(audit_access)])
async def all_health():
    async def bounded(component: str):
        try:
            result = await asyncio.wait_for(asyncio.to_thread(probe, component), timeout=PROBE_TIMEOUT)
        except TimeoutError:
            result = {"status": "unavailable", "response_time_ms": round(PROBE_TIMEOUT * 1000)}
        return component, {**result, "owner": MODULE_PROBES[component][1]}

    return dict(await asyncio.gather(*(bounded(name) for name in MODULE_PROBES)))


@router.get("/api/shopping/health", dependencies=[service_access("audit")])
def shopping_health():
    return component_status("shopping-agent")


@router.get("/api/merchant/health", dependencies=[service_access("audit")])
def merchant_health():
    return component_status("merchant")


@router.get("/api/wallet/health", dependencies=[service_access("audit")])
def wallet_health():
    return component_status("secure-wallet")


@router.get("/api/bank/health", dependencies=[service_access("audit")])
def bank_health():
    return component_status("mock-bank")


@router.get("/api/audit/health/self", dependencies=[service_access("audit")])
def audit_health():
    return component_status("audit")


@router.get("/api/{component}/health", include_in_schema=False, dependencies=[service_access("audit")])
def component_health(component: str):
    if component not in MODULE_PROBES:
        raise HTTPException(status_code=404, detail="Unknown component")
    return component_status(component)


@router.post("/api/admin/reset/{component}", dependencies=[Depends(admin_access)])
def reset_component(component: str, request: Request, db: Session = Depends(write_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    if component == "audit":
        db.execute(delete(AuditEvent))
        audit(db, "audit", "admin.reset", "success", trace_id(request), {"component": component})
        return {"component": component, "reset": True, "cascaded_components": []}
    # Demo entities form one referential chain. Resetting an upstream component
    # therefore clears the shared fixture transaction to avoid orphan evidence.
    clear_all_component_data(db)
    seed(db)
    audit(db, "audit", "admin.reset", "success", trace_id(request), {"component": component})
    return {"component": component, "reset": True, "cascaded_components": sorted(allowed - {component})}


@router.post("/api/admin/prepare/{component}", dependencies=[Depends(admin_access)])
def prepare_component_data(component: str, request: Request, db: Session = Depends(write_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    seed(db)
    audit(db, "audit", "admin.prepare", "success", trace_id(request), {"component": component})
    return {"component": component, "sample_data_ready": True}


@router.post("/api/admin/reset-all", dependencies=[Depends(admin_access)])
def reset_all(request: Request, db: Session = Depends(write_db)):
    clear_all_component_data(db)
    seed(db)
    audit(db, "audit", "admin.reset", "success", trace_id(request), {"component": "all"})
    return {"reset": True, "scenario": "A-happy-path-ready"}


@router.post("/api/admin/scenarios/{code}", dependencies=[Depends(admin_access)])
def prepare_scenario(code: str, request: Request, db: Session = Depends(write_db)):
    account = db.get(Account, "account-demo")
    product = db.get(Product, "product-sony")
    settings = {
        "A": (Decimal("500.00"), Decimal("250.00"), 12, "Happy path"),
        "B": (Decimal("40.00"), Decimal("250.00"), 12, "Insufficient funds"),
        "C": (Decimal("500.00"), Decimal("50.00"), 12, "Payment limit exceeded"),
        "D": (Decimal("500.00"), Decimal("250.00"), 0, "Out of stock"),
        "E": (Decimal("500.00"), Decimal("250.00"), 12, "Idempotency replay"),
        "F": (Decimal("500.00"), Decimal("250.00"), 12, "Conflicting idempotency request"),
        "G": (Decimal("500.00"), Decimal("250.00"), 12, "Daily limit exceeded"),
    }
    if code not in settings:
        raise HTTPException(status_code=404, detail="Scenario must be A–G")
    balance, limit, stock, label = settings[code]
    account.balance, account.payment_limit, product.stock = balance, limit, stock
    account.daily_limit = Decimal("100.00") if code == "G" else Decimal("500.00")
    audit(db, "audit", "admin.scenario.prepared", "success", trace_id(request), {"scenario": code})
    return {"scenario": code, "label": label, "prepared": True}
