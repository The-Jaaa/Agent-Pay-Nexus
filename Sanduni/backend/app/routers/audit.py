import json
import os
from decimal import Decimal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ..common import audit, iso, uid
from ..database import get_db
from ..demo_data import clear_all_component_data, seed
from ..models import Account, AuditEvent, Product
from ..schemas import AuditSubmission


router = APIRouter()
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "agentpay-demo-admin")


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Authorized demo administrator required")


@router.post("/api/audit/events", status_code=202)
def submit_audit_event(body: AuditSubmission, db: Session = Depends(get_db)):
    if body.outcome not in {"success", "failure", "approved", "declined", "rejected", "pending"}:
        raise HTTPException(status_code=422, detail="A recognized outcome is required")
    audit(db, body.component, body.event_type, body.outcome, body.trace_id, body.details, body.transaction_id)
    db.commit()
    return {"accepted": True}


@router.get("/api/audit/events")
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
    rows = db.scalars(stmt.order_by(AuditEvent.created_at.desc()).limit(limit)).all()
    return [{"id": row.id, "trace_id": row.trace_id, "transaction_id": row.transaction_id, "component": row.component, "event_type": row.event_type, "outcome": row.outcome, "details": json.loads(row.details_json), "created_at": iso(row.created_at)} for row in rows]


@router.get("/api/health")
def all_health(db: Session = Depends(get_db)):
    db.scalar(select(func.count()).select_from(Product))
    return {name: {"status": "healthy", "owner": owner} for name, owner in {
        "shopping-agent": "Jayalath J.H.P.H.K.",
        "merchant": "Dahamsa WKMS",
        "secure-wallet": "Seneviratne MVTP",
        "audit": "Udeshika P S",
        "mock-bank": "Kamburawala K.K.D.S.V.",
    }.items()}


@router.get("/api/{component}/health")
def component_health(component: str):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "audit", "mock-bank"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    return {"component": component, "status": "healthy"}


@router.post("/api/admin/reset/{component}", dependencies=[Depends(require_admin)])
def reset_component(component: str, db: Session = Depends(get_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    if component == "audit":
        db.execute(delete(AuditEvent))
        db.commit()
        return {"component": component, "reset": True, "cascaded_components": []}
    # Demo entities form one referential chain. Resetting an upstream component
    # therefore clears the shared fixture transaction to avoid orphan evidence.
    clear_all_component_data(db)
    seed(db)
    return {"component": component, "reset": True, "cascaded_components": sorted(allowed - {component})}


@router.post("/api/admin/prepare/{component}", dependencies=[Depends(require_admin)])
def prepare_component_data(component: str, db: Session = Depends(get_db)):
    allowed = {"shopping-agent", "merchant", "secure-wallet", "mock-bank", "audit"}
    if component not in allowed:
        raise HTTPException(status_code=404, detail="Unknown component")
    seed(db)
    if component == "audit":
        audit(db, "audit", "demo.fixture.prepared", "success", uid("trace"), {"fixture": "audit-empty-timeline"})
        db.commit()
    return {"component": component, "sample_data_ready": True}


@router.post("/api/admin/reset-all", dependencies=[Depends(require_admin)])
def reset_all(db: Session = Depends(get_db)):
    clear_all_component_data(db)
    seed(db)
    return {"reset": True, "scenario": "A-happy-path-ready"}


@router.post("/api/admin/scenarios/{code}", dependencies=[Depends(require_admin)])
def prepare_scenario(code: str, db: Session = Depends(get_db)):
    if code not in {"A", "B", "C", "D", "E", "F"}:
        raise HTTPException(status_code=404, detail="Scenario must be A–F")
    account = db.get(Account, "account-demo")
    product = db.get(Product, "product-sony")
    settings = {
        "A": (Decimal("500.00"), Decimal("250.00"), 12, "Happy path"),
        "B": (Decimal("40.00"), Decimal("250.00"), 12, "Insufficient funds"),
        "C": (Decimal("500.00"), Decimal("50.00"), 12, "Payment limit exceeded"),
        "D": (Decimal("500.00"), Decimal("250.00"), 0, "Out of stock"),
        "E": (Decimal("500.00"), Decimal("250.00"), 12, "Idempotency replay"),
        "F": (Decimal("500.00"), Decimal("250.00"), 12, "Conflicting idempotency request"),
    }
    balance, limit, stock, label = settings[code]
    account.balance, account.payment_limit, product.stock = balance, limit, stock
    db.commit()
    return {"scenario": code, "label": label, "prepared": True}
