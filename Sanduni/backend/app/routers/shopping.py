"""HTTP endpoints and compatibility adapters for the Shopping Agent."""

from collections.abc import Callable
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from ..agent_telemetry import agent_span, tool_span
from ..common import uid
from ..contracts import CartSelection, WalletDecision
from ..database import get_db, write_db
from ..models import ShoppingRequest, ShoppingSession
from ..schemas import SessionCreate
from ..services import shopping_service as shopping
from ..services.shopping_service import audit_session_failure as audit_session_failure
from ..services.shopping_service import include_explicit_keywords as include_explicit_keywords
from ..services.shopping_service import payment_outcome as payment_outcome
from ..services.shopping_service import progress as progress
from ..services.shopping_service import rejection_message as rejection_message
from ..services.shopping_service import validated_gemini_terms as validated_gemini_terms
from ..transport import bind_trace, error_payload, fail, service_access, trace_id
from .merchant import failed_cart_attempt, failed_checkout_attempt

router = APIRouter()
READ_DB = Depends(get_db)
WRITE_DB = Depends(write_db)
AGENT_IDENTITY = service_access(shopping.SHOPPING_COMPONENT)


def _call_service[Result](operation: Callable[..., Result], *args, **kwargs) -> Result:
    try:
        return operation(*args, **kwargs)
    except shopping.ShoppingError as exc:
        fail(exc.status_code, exc.code, exc.detail)


def interpret(body: SessionCreate) -> dict:
    """Interpret a validated request using rules, preserving the legacy HTTP error mapping."""
    return _call_service(shopping.interpret, body.query, body.budget, body.constraints)


def understand(body: SessionCreate) -> dict:
    """Resolve validated request terms, returning the provider or rules interpretation."""
    return _call_service(shopping.understand, body.query, body.budget, body.constraints)


def get_session(db: Session, session_id: str, lock: bool = False) -> ShoppingSession:
    """Load a session for Merchant and Wallet callers or raise the existing 404."""
    return _call_service(shopping.get_session, db, session_id, lock=lock)


def session_request(db: Session, session: ShoppingSession) -> ShoppingRequest:
    """Return a session's saved request or raise its existing 404."""
    return _call_service(shopping.session_request, db, session)


def understood_request(settings: dict, row: ShoppingRequest, session: ShoppingSession) -> dict:
    """Read search terms from the stored request, including legacy session settings."""
    return _call_service(shopping.understood_request, settings, row, session)


def record_handoff(db: Session, session: ShoppingSession, checkout_id: str) -> None:
    """Record the checkout handoff for Wallet callers or map a missing request to 404."""
    _call_service(shopping.record_handoff, db, session, checkout_id)


def handle_mandates(db: Session, session: ShoppingSession, body: WalletDecision) -> dict:
    """Forward a validated Wallet decision and return the Merchant result."""
    evidence = body.checkout_mandate.model_dump() if body.checkout_mandate is not None else None
    return _call_service(shopping.handle_mandates, db, session, body.checkout_id, body.decision, evidence)


REQUEST_UNDERSTANDING = Depends(understand)


class SessionCreationRoute(APIRoute):
    """Trace session creation, including failures before the endpoint runs."""

    def get_route_handler(self):
        """Wrap the FastAPI handler to audit invalid requests and rolled-back writes."""
        handle = super().get_route_handler()

        async def audited(request: Request):
            request.state.shopping_session_id = uid("session")
            with agent_span("create_session", request.state.shopping_session_id, trace_id(request)):
                try:
                    return await handle(request)
                except (HTTPException, RequestValidationError) as exc:
                    # Audit request validation and rolled-back writes without recording the request body.
                    code = (
                        "invalid_input"
                        if isinstance(exc, RequestValidationError)
                        else error_payload(exc)["code"]
                    )
                    await run_in_threadpool(audit_session_failure, trace_id(request), code)
                    raise

        return audited


def create_session(
    body: SessionCreate,
    request: Request,
    understanding: dict = REQUEST_UNDERSTANDING,
    db: Session = WRITE_DB,
):
    """Open a session from the validated request and return it, or return its domain error."""
    return _call_service(
        shopping.create_session,
        db,
        request.state.shopping_session_id,
        trace_id(request),
        body.shopper_id,
        body.query,
        body.budget,
        body.constraints,
        understanding,
    )


router.add_api_route(
    "/api/shopping/sessions",
    create_session,
    methods=["POST"],
    status_code=HTTPStatus.CREATED,
    route_class_override=SessionCreationRoute,
)


@router.get("/api/shopping/agent-identity")
def agent_identity_status(request: Request, caller: str = AGENT_IDENTITY, db: Session = WRITE_DB):
    """Return the verified caller, auth method and configured AgentID mode after authentication."""
    return shopping.record_agent_identity(db, caller, request.state.caller_auth, trace_id(request))


@router.get("/api/shopping/sessions")
def list_sessions(db: Session = READ_DB):
    """Return summaries of the stored Shopping sessions."""
    return shopping.list_sessions(db)


@router.get("/api/shopping/sessions/{id}/offers")
def offers(id: str, request: Request, db: Session = WRITE_DB):
    """Return offers for a session ID or map a missing session or request to 404."""
    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    with agent_span("offers", id, session.trace_id), tool_span("search_catalogue"):
        return _call_service(shopping.get_offers, db, session)


@router.post("/api/shopping/sessions/{id}/select")
def select_offer(id: str, body: CartSelection, request: Request, db: Session = WRITE_DB):
    """Create a checkout from the selection or return the existing audited rejection."""
    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    with agent_span("select_offer", id, session.trace_id), tool_span("create_checkout"):
        try:
            return _call_service(shopping.select_offer, db, session, body.product_id, body.quantity)
        except shopping.CheckoutAttemptError as exc:
            # Returning the Merchant response commits the rejection audit after savepoint rollback.
            if exc.cart_id is None:
                return failed_cart_attempt(db, exc.cause, session.trace_id, exc.product_id)
            return failed_checkout_attempt(db, exc.cause, session.trace_id, exc.cart_id)


@router.post("/api/shopping/sessions/{id}/mandates", dependencies=[service_access("secure-wallet")])
def mandates(id: str, body: WalletDecision, request: Request, db: Session = WRITE_DB):
    """Authenticate the Wallet, then apply its decision or return the existing session error."""
    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    return handle_mandates(db, session, body)


@router.get("/api/shopping/sessions/{id}/progress")
def session_progress(id: str, request: Request, db: Session = READ_DB):
    """Return the timeline for a session ID or return its existing 404."""
    session = get_session(db, id)
    bind_trace(request, session.trace_id)
    return shopping.get_progress(db, session.id)
