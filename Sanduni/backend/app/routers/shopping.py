import json
import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from .. import agent_identity
from ..agent_telemetry import agent_span, tool_span
from ..common import audit, uid
from ..contracts import CartSelection, CheckoutVerification, ReviewCreation, WalletDecision, money, timestamp
from ..database import SessionLocal, get_db, write_db
from ..models import SessionProgress, ShoppingRequest, ShoppingSession
from ..schemas import SessionCreate
from ..shopping_gemini import configured_gemini_keys, gemini_interpret
from ..transport import bind_trace, error_payload, fail, service_access, trace_id
from .merchant import (
    catalogue,
    create_snapshot,
    failed_cart_attempt,
    failed_checkout_attempt,
    snapshot_payload,
    update_cart,
    verification,
)


router = APIRouter()
STOP_WORDS = {
    "a", "an", "the", "i", "me", "my", "buy", "want", "need", "find", "please", "would", "like",
    "to", "of", "pair", "pairs", "for", "with", "some", "something", "cheap", "affordable",
    "usd", "dollars", "dollar", "budget", "under", "and", "maximum", "max", "at", "up", "units", "unit",
    "ignore", "disregard", "most", "least", "expensive", "pricey", "cheaper", "cheapest", "inexpensive",
    "best", "top", "limit", "price", "cost", "nothing", "too",
}
# Greetings and conversational filler. They never name a product, and because every keyword must match
# the catalogue, leaving them in would turn "hello there" or "can you get me headphones" into a failed search.
CONVERSATIONAL = {
    "hello", "hi", "hey", "hiya", "howdy", "greetings", "there", "good", "morning", "afternoon", "evening",
    "thanks", "thank", "you", "cheers", "ok", "okay", "yes", "no", "so", "just", "how", "are", "is", "it",
    "what", "do", "does", "have", "has", "can", "could", "will", "get", "show", "looking", "look", "help",
    "anything", "any", "your", "we", "us", "our", "in", "on", "am",
    "m", "s", "d", "ll", "re", "ve",  # left over from contractions such as "I'm" and "I'd"
}
NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
           "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
BUDGET = re.compile(
    r"\b(?:up\s+to|under|below|(?:budget|max(?:imum)?)(?:\s+of)?)"
    r"\s*:?\s*(?:usd\s+|\$\s*)?"
    r"([0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]{1,2})?|[0-9]+(?:\.[0-9]{1,2})?)"
    r"(?![a-z0-9]|[.,][0-9])"
)
QUANTITY = re.compile(
    r"^\s*(?:please\s+)?"
    r"(?:(?:i\s+(?:want|need|would\s+like)(?:\s+to\s+buy)?|(?:buy|find)(?:\s+me)?)\s+)?"
    r"([0-9]+|one|two|three|four|five|six|seven|eight|nine|ten)(?:\s*x)?\b"
)
GEMINI_KEYWORD = re.compile(r"[a-z0-9 -]{1,40}")


def include_explicit_keywords(keywords: list[str], extra: object) -> list[str]:
    if isinstance(extra, list) and all(isinstance(word, str) for word in extra):
        return list(dict.fromkeys([*keywords, *(word.casefold().strip() for word in extra if word.strip())]))
    return keywords


def interpret(body: SessionCreate) -> dict:
    text = body.query.casefold()
    amounts = (Decimal(match[1].replace(",", "")) for match in BUDGET.finditer(text))
    max_price = min([body.budget, *amounts])
    quantity_match = QUANTITY.match(text)
    quantity = 1
    if quantity_match:
        word = quantity_match[1]
        quantity = int(word) if word.isdecimal() else NUMBERS[word]
        text = text[quantity_match.end():]
    explicit = body.constraints.get("quantity")
    if type(explicit) is int:
        quantity = explicit
    ceiling = body.constraints.get("max_price")
    if ceiling is not None:
        try:
            value = Decimal(str(ceiling))
            if not value.is_finite() or value <= 0:
                raise InvalidOperation
            max_price = min(max_price, value)
        except InvalidOperation:
            fail(422, "invalid_budget", "The explicit maximum price must be positive")
    words = re.findall(r"[a-z0-9]+", BUDGET.sub(" ", text))
    keywords = list(dict.fromkeys(
        word for word in words
        if not word.isdecimal() and word not in STOP_WORDS and word not in CONVERSATIONAL and word not in NUMBERS
    ))
    keywords = include_explicit_keywords(keywords, body.constraints.get("keywords"))
    return {"keywords": keywords, "max_price": money(max_price.quantize(Decimal("0.01"), rounding=ROUND_DOWN)),
            "quantity": quantity}


def validated_gemini_terms(result: dict) -> tuple[list[str], Decimal | None, int] | None:
    terms = result.get("keywords")
    if not isinstance(terms, list) or not 1 <= len(terms) <= 8:
        return None
    keywords = []
    for term in terms:
        if not isinstance(term, str):
            return None
        term = term.strip().casefold()
        if GEMINI_KEYWORD.fullmatch(term) is None:
            return None
        for word in term.split():
            if not any(char.isalnum() for char in word):
                return None
            if word not in STOP_WORDS and word not in CONVERSATIONAL and word not in NUMBERS and word not in keywords:
                keywords.append(word)
    if not keywords:
        return None

    quantity = result.get("quantity")
    if quantity is None:
        quantity = 1
    if type(quantity) is not int or not 1 <= quantity <= 10:
        return None

    ceiling = result.get("max_price")
    if ceiling is not None:
        if type(ceiling) not in (int, float, Decimal):
            return None
        ceiling = Decimal(str(ceiling))
        if not ceiling.is_finite() or ceiling <= 0:
            return None
    return keywords[:3], ceiling, quantity


@tool_span("interpret_request")
def understand(body: SessionCreate) -> dict:
    rules = interpret(body)
    query = body.query
    for key in sorted(configured_gemini_keys(), key=len, reverse=True):
        query = re.sub(re.escape(key), " ", query, flags=re.IGNORECASE)
    metadata = {}
    if query != body.query:
        metadata["redacted_query"] = query.strip()
        rules["keywords"] = interpret(body.model_copy(update={"query": query}))["keywords"]
    failures: list[str] = []
    routes: list[str] = []
    result = gemini_interpret(body.query, body.budget, on_failure=failures.append, on_route=routes.append)
    if routes:
        metadata["llm_route"] = routes[0]
    if result is not None:
        terms = validated_gemini_terms(result)
        if terms is not None:
            keywords, ceiling, quantity = terms
            max_price = Decimal(rules["max_price"])
            if ceiling is not None:
                max_price = min(max_price, ceiling)
            explicit_quantity = body.constraints.get("quantity")
            if type(explicit_quantity) is int:
                quantity = explicit_quantity
            return {
                "keywords": include_explicit_keywords(keywords, body.constraints.get("keywords")),
                "max_price": money(max_price.quantize(Decimal("0.01"), rounding=ROUND_DOWN)),
                "quantity": quantity,
                "interpreted_by": "gemini",
                **metadata,
            }
        failures.append("gemini_invalid")
    understood = {**rules, "interpreted_by": "rules", **metadata}
    if failures:
        understood["fallback_reason"] = failures[0]
    return understood


def get_session(db: Session, session_id: str, lock: bool = False) -> ShoppingSession:
    session = db.get(ShoppingSession, session_id, with_for_update=lock)
    if session is None:
        fail(404, "session_not_found", "Shopping session not found")
    return session


def session_request(db: Session, session: ShoppingSession) -> ShoppingRequest:
    row = db.scalar(select(ShoppingRequest).where(ShoppingRequest.session_id == session.id))
    if row is None:
        fail(404, "session_request_not_found", "Shopping request not found")
    return row


def progress(db: Session, session: ShoppingSession, step: str, message: str):
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, step=step, message=message))


def audit_session_failure(trace: str, code: str) -> None:
    with SessionLocal.begin() as db:
        audit(db, "shopping-agent", "shopping.session.created", "failure", trace, {"reason": code})


class SessionCreationRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def audited(request: Request):
            request.state.shopping_session_id = uid("session")
            with agent_span("create_session", request.state.shopping_session_id, trace_id(request)):
                try:
                    return await handle(request)
                except (HTTPException, RequestValidationError) as exc:
                    # Request validation and rolled-back session writes stay auditable without recording the body.
                    code = "invalid_input" if isinstance(exc, RequestValidationError) else error_payload(exc)["code"]
                    await run_in_threadpool(audit_session_failure, trace_id(request), code)
                    raise

        return audited


def create_session(
    body: SessionCreate, request: Request, understanding: dict = Depends(understand), db: Session = Depends(write_db),
):
    trace = trace_id(request)
    if db.scalar(select(ShoppingSession.id).where(ShoppingSession.trace_id == trace)):
        fail(409, "trace_in_use", "This trace already belongs to a shopping session")
    understood = {field: understanding[field] for field in ("keywords", "max_price", "quantity")}
    source = {
        field: understanding[field] for field in ("interpreted_by", "fallback_reason", "llm_route")
        if field in understanding
    }
    query = understanding.get("redacted_query", body.query)
    unclear = not understood["keywords"] or not 1 <= understood["quantity"] <= 10 or Decimal(understood["max_price"]) <= 0
    session = ShoppingSession(id=request.state.shopping_session_id, shopper_id=body.shopper_id, trace_id=trace,
                              budget=body.budget, status="clarification_required" if unclear else "offers_ready")
    db.add(session)
    db.flush()
    settings = {"input": body.constraints, "understood": understood}
    if source["interpreted_by"] == "gemini":
        settings["interpreted_by"] = "gemini"
    db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=query,
                           constraints_json=json.dumps(settings)))
    audit(db, "shopping-agent", "shopping.session.created", "success", trace, {"session_id": session.id, **source})
    response = {"id": session.id, "trace_id": trace, "status": session.status, "query": query,
                "budget": money(body.budget), "currency": "USD", "understood": understood, **source}
    if unclear:
        clarification = "Specify a product, a positive budget, and a quantity from 1 to 10."
        response["clarification"] = clarification
        progress(db, session, "clarification_required", clarification)
        audit(db, "shopping-agent", "shopping.request.clarification_requested", "pending", trace,
              {"session_id": session.id})
    return response


router.add_api_route(
    "/api/shopping/sessions", create_session, methods=["POST"], status_code=201,
    route_class_override=SessionCreationRoute,
)


@router.get("/api/shopping/agent-identity")
def agent_identity_status(request: Request, caller: str = service_access("shopping-agent"),
                          db: Session = Depends(write_db)):
    auth = request.state.caller_auth
    audit(db, caller, "agent.identity.verified", "success", trace_id(request), {"auth": auth})
    return {"caller": caller, "auth": auth, "mode": agent_identity.settings().mode}


@router.get("/api/shopping/sessions")
def list_sessions(db: Session = Depends(get_db)):
    return [{"id": row.id, "trace_id": row.trace_id, "status": row.status, "budget": money(row.budget),
             "currency": row.currency, "created_at": timestamp(row.created_at)}
            for row in db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc()))]


def understood_request(settings: dict, row: ShoppingRequest, session: ShoppingSession) -> dict:
    if "understood" in settings:
        return settings["understood"]
    # Sessions created before the contract kept only the original constraints.
    return interpret(SessionCreate(shopper_id=session.shopper_id, query=row.query,
                                   budget=session.budget, constraints=settings))


def record_handoff(db: Session, session: ShoppingSession, checkout_id: str):
    row = session_request(db, session)
    settings = json.loads(row.constraints_json)
    if settings.get("checkout_id") != checkout_id:
        row.constraints_json = json.dumps({
            **settings, "understood": understood_request(settings, row, session), "checkout_id": checkout_id,
        })
        session.status = "awaiting_wallet_approval"
        progress(db, session, "wallet_handoff", "Merchant-signed checkout sent to Secure Wallet")


@router.get("/api/shopping/sessions/{id}/offers")
def offers(id: str, request: Request, db: Session = Depends(write_db)):
    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    with agent_span("offers", id, session.trace_id), tool_span("search_catalogue"):
        if session.status == "clarification_required":
            return []
        row = session_request(db, session)
        settings = json.loads(row.constraints_json)
        understood = understood_request(settings, row, session)
        if not understood["keywords"] or not 1 <= understood["quantity"] <= 10:
            return []
        cap = Decimal(understood["max_price"]) / understood["quantity"]
        matches = catalogue(db, understood["keywords"], cap)
        audit_details = {"session_id": id}
        if settings.get("interpreted_by") == "gemini":
            audit_details["keyword_source"] = "gemini"
            if not matches:
                rules = interpret(SessionCreate(shopper_id=session.shopper_id, query=row.query,
                                              budget=session.budget, constraints=settings["input"]))
                if rules["keywords"]:
                    rule_matches = catalogue(db, rules["keywords"], cap)
                    if rule_matches:
                        matches = rule_matches
                        audit_details["keyword_source"] = "rules_fallback"
        audit(db, "shopping-agent", "shopping.catalogue.searched", "success", session.trace_id,
              {**audit_details, "offers": len(matches)})
        progress(db, session, "catalogue_search", f"Merchant catalogue returned {len(matches)} matching offers")
        return [{"product_id": row["id"], **{field: row[field] for field in ("name", "price", "currency", "stock", "category", "image_url")}}
                for row in matches]


@router.post("/api/shopping/sessions/{id}/select")
def select_offer(id: str, body: CartSelection, request: Request, db: Session = Depends(write_db)):
    from .wallet import create_review, needs_fresh_review

    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    with agent_span("select_offer", id, session.trace_id), tool_span("create_checkout"):
        if session.status == "clarification_required":
            fail(409, "clarification_required", "Clarify the shopping request before creating a checkout")
        row = session_request(db, session)
        settings = json.loads(row.constraints_json)
        understood = understood_request(settings, row, session)
        prior = settings.get("checkout_id")
        fresh = bool(prior and needs_fresh_review(db, prior))
        cart = None
        try:
            with db.begin_nested():
                cart = update_cart(db, id, body, session.trace_id, Decimal(understood["max_price"]))
                snapshot, _created = create_snapshot(db, cart["cart_id"], session.trace_id, fresh=fresh)
        except HTTPException as exc:
            if cart is None:
                return failed_cart_attempt(db, exc, session.trace_id, body.product_id)
            return failed_checkout_attempt(db, exc, session.trace_id, cart["cart_id"])
        terms = snapshot_payload(snapshot)
        evidence = {"checkout_id": snapshot.id, "checkout_hash": snapshot.checkout_hash, "currency": terms["currency"]}
        create_review(db, ReviewCreation(
            checkout_id=snapshot.id, checkout_jwt=snapshot.checkout_jwt, session_id=id,
            mandate_content={
                "checkout": {**evidence, "total": terms["total"]},
                "payment": {**evidence, "merchant_id": snapshot.merchant_id, "amount": terms["total"]},
            },
        ), session.trace_id, cart["cart_id"])
        record_handoff(db, session, snapshot.id)
        return {"cart_id": cart["cart_id"], **{field: terms[field] for field in ("checkout_id", "checkout_jwt", "expires_at")}}


def handle_mandates(db: Session, session: ShoppingSession, body: WalletDecision) -> dict:
    with agent_span("mandates", session.id, session.trace_id), tool_span("submit_mandates"):
        row = session_request(db, session)
        if json.loads(row.constraints_json).get("checkout_id") != body.checkout_id:
            return {"accepted": False, "result": "rejected", "reason": "checkout_not_current"}
        if body.decision == "approved":
            response = verification(db, CheckoutVerification(
                checkout_id=body.checkout_id, checkout_mandate=body.checkout_mandate,
            ), session.trace_id)
        else:
            response = {"result": body.decision}
        outcome = response["result"]
        if session.status != "completed":
            next_status = {"accepted": "approved_for_payment", "pending": "awaiting_wallet_approval",
                           "rejected": "checkout_rejected"}[outcome]
            if session.status != next_status:
                session.status = next_status
                progress(db, session, f"checkout_{outcome}", f"Checkout decision: {outcome}")
        return {"accepted": outcome == "accepted", **response}


# Plain-language explanations for the reason codes the Bank and Merchant return with an unsuccessful payment.
REJECTION_REASONS = {
    "insufficient_funds": "The bank declined the payment: there are not enough funds in the account.",
    "daily_limit_exceeded": "The bank declined the payment: it would exceed the account's daily spending limit.",
    "payment_limit_exceeded": "The bank declined the payment: it is over the account's single-payment limit.",
    "account_inactive": "The bank declined the payment: the account is not active.",
    "invalid_mandate": "The bank rejected the payment because the payment mandate was not valid.",
    "mandate_expired": "The bank rejected the payment because the payment mandate had expired.",
    "mandate_already_used": "The bank rejected the payment because the payment mandate had already been used.",
    "checkout_not_payable": "The Merchant could no longer accept payment for this checkout.",
    "checkout_terms_changed": "The Merchant rejected the order because the checkout terms changed.",
}


def rejection_message(reason: str | None) -> str:
    if reason in REJECTION_REASONS:
        return REJECTION_REASONS[reason]
    return f"Payment or order rejected (reason: {reason})." if reason else "Payment or order rejected."


def payment_outcome(db: Session, session: ShoppingSession, result: dict):
    next_status = "completed" if result["status"] == "completed" else "payment_rejected"
    if session.status != next_status:
        session.status = next_status
        message = "Order completed" if next_status == "completed" else rejection_message(result.get("reason"))
        progress(db, session, next_status, message)


@router.post("/api/shopping/sessions/{id}/mandates", dependencies=[service_access("secure-wallet")])
def mandates(id: str, body: WalletDecision, request: Request, db: Session = Depends(write_db)):
    session = get_session(db, id, lock=True)
    bind_trace(request, session.trace_id)
    return handle_mandates(db, session, body)


@router.get("/api/shopping/sessions/{id}/progress")
def session_progress(id: str, request: Request, db: Session = Depends(get_db)):
    session = get_session(db, id)
    bind_trace(request, session.trace_id)
    rows = db.scalars(select(SessionProgress).where(SessionProgress.session_id == id).order_by(SessionProgress.created_at))
    return [{"step": row.step, "message": row.message, "created_at": timestamp(row.created_at)} for row in rows]
