"""Shopping Agent HTTP API (/api/shopping/...). Thin: each endpoint calls the ShoppingAgent class."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import SessionCreate, SessionRefine
from .service import AgentError, ShoppingAgent
from .stream import progress_events, session_exists

router = APIRouter(prefix="/api/shopping")


def agent(db: Session = Depends(get_db)) -> ShoppingAgent:
    return ShoppingAgent(db)


def refused(error: AgentError) -> HTTPException:
    return HTTPException(status_code=error.status_code, detail=error.detail)


@router.post("/sessions", status_code=201)
def create_session(body: SessionCreate, shopping_agent: ShoppingAgent = Depends(agent)):
    try:
        return shopping_agent.start_session(body.shopper_id, body.query, body.budget, body.constraints)
    except AgentError as error:
        raise refused(error) from error


@router.post("/sessions/{session_id}/refine")
def refine_session(session_id: str, body: SessionRefine, shopping_agent: ShoppingAgent = Depends(agent)):
    """A follow-up in the same conversation refines the last search. Returns refined=false when the message is a
    new request instead, so the client starts a new session."""
    try:
        return shopping_agent.refine(session_id, body.message)
    except AgentError as error:
        raise refused(error) from error


@router.get("/sessions")
def list_sessions(limit: int = Query(default=50, ge=1, le=500), shopping_agent: ShoppingAgent = Depends(agent)):
    """Past requests, newest first (at most `limit`)."""
    return shopping_agent.list_sessions(limit)


@router.get("/sessions/{session_id}/progress")
def session_progress(session_id: str, shopping_agent: ShoppingAgent = Depends(agent)):
    return shopping_agent.progress(session_id)


@router.get("/sessions/{session_id}/events", response_class=StreamingResponse,
            responses={200: {"content": {"text/event-stream": {}}, "description": "Server-Sent Events stream of session progress"}})
def session_events(session_id: str, timeout: int = Query(default=300, ge=1, le=900), last_event_id: str | None = Header(default=None)):
    if not session_exists(session_id):
        raise HTTPException(status_code=404, detail="Shopping session not found")
    start = int(last_event_id) if last_event_id and last_event_id.isdigit() else 0
    return StreamingResponse(progress_events(session_id, start, timeout), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.post("/checkouts/{checkout_id}/mandate-contents", status_code=201)
def request_trusted_surface_review(checkout_id: str, shopping_agent: ShoppingAgent = Depends(agent)):
    try:
        return shopping_agent.request_review(checkout_id)
    except AgentError as error:
        raise refused(error) from error


@router.post("/checkouts/{checkout_id}/checkout-mandate")
def submit_checkout_mandate(checkout_id: str, shopping_agent: ShoppingAgent = Depends(agent)):
    """Shopping Agent relays the user-authorized CheckoutMandate to the Merchant and reports the result to the Wallet."""
    try:
        return shopping_agent.submit_checkout_mandate(checkout_id)
    except AgentError as error:
        raise refused(error) from error
