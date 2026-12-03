import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import as_float, audit, iso, uid
from ..database import get_db
from ..models import SessionProgress, ShoppingRequest, ShoppingSession
from ..schemas import SessionCreate


router = APIRouter()


@router.post("/api/shopping/sessions", status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)):
    session = ShoppingSession(id=uid("session"), shopper_id=body.shopper_id, trace_id=uid("trace"), budget=body.budget, status="offers_ready")
    db.add(session)
    db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=body.query, constraints_json=json.dumps(body.constraints)))
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, step="catalogue_search", message="Merchant catalogue searched using the shopper constraints"))
    audit(db, "shopping-agent", "shopping.session.created", "success", session.trace_id, {"session_id": session.id, "budget": str(body.budget)})
    db.commit()
    return {"id": session.id, "trace_id": session.trace_id, "status": session.status, "budget": as_float(session.budget), "query": body.query}


@router.get("/api/shopping/sessions")
def list_sessions(db: Session = Depends(get_db)):
    rows = db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc())).all()
    return [{"id": row.id, "trace_id": row.trace_id, "status": row.status, "budget": as_float(row.budget), "created_at": iso(row.created_at)} for row in rows]


@router.get("/api/shopping/sessions/{session_id}/progress")
def session_progress(session_id: str, db: Session = Depends(get_db)):
    rows = db.scalars(select(SessionProgress).where(SessionProgress.session_id == session_id).order_by(SessionProgress.created_at)).all()
    return [{"step": row.step, "message": row.message, "created_at": iso(row.created_at)} for row in rows]
