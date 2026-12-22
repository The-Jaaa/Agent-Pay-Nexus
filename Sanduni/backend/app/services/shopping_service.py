"""Shopping request interpretation, session transitions, and checkout coordination."""

import json
import re
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from http import HTTPStatus

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import agent_identity
from ..agent_telemetry import agent_span, tool_span
from ..common import audit, uid
from ..constants import (
    DEFAULT_CURRENCY,
    MAX_QUANTITY,
    MONEY_DECIMAL_PLACES,
    OrderStatus,
    ReviewStatus,
    SessionStatus,
)
from ..contracts import CartSelection, CheckoutVerification, ReviewCreation, money, timestamp
from ..database import SessionLocal
from ..errors import ServiceError
from ..models import SessionProgress, ShoppingRequest, ShoppingSession
from ..schemas import SessionCreate
from ..shopping_gemini import (
    GEMINI_PROVIDER,
    INVALID_GEMINI_RESPONSE,
    configured_gemini_keys,
    gemini_interpret,
)
from .merchant_service import catalogue, create_snapshot, snapshot_payload, update_cart, verification

SHOPPING_COMPONENT = "shopping-agent"
DEFAULT_QUANTITY = 1
PRICE_QUANTUM = Decimal(10) ** -MONEY_DECIMAL_PLACES
GEMINI_MAX_TERMS = 8
GEMINI_KEYWORD_LENGTH = 40
GEMINI_MAX_KEYWORDS = 3
RULES_SOURCE = "rules"
RULES_FALLBACK_SOURCE = "rules_fallback"
MANDATE_ACCEPTED = "accepted"
MANDATE_REJECTED = ReviewStatus.REJECTED.value
STATUS_AFTER_MANDATE = {
    MANDATE_ACCEPTED: SessionStatus.APPROVED_FOR_PAYMENT,
    ReviewStatus.PENDING: SessionStatus.AWAITING_WALLET_APPROVAL,
    MANDATE_REJECTED: SessionStatus.CHECKOUT_REJECTED,
}
SESSION_CREATED_EVENT = "shopping.session.created"
STOP_WORDS = {
    "a",
    "an",
    "the",
    "i",
    "me",
    "my",
    "buy",
    "want",
    "need",
    "find",
    "please",
    "would",
    "like",
    "to",
    "of",
    "pair",
    "pairs",
    "for",
    "with",
    "some",
    "something",
    "cheap",
    "affordable",
    "usd",
    "dollars",
    "dollar",
    "budget",
    "under",
    "and",
    "maximum",
    "max",
    "at",
    "up",
    "units",
    "unit",
    "ignore",
    "disregard",
    "most",
    "least",
    "expensive",
    "pricey",
    "cheaper",
    "cheapest",
    "inexpensive",
    "best",
    "top",
    "limit",
    "price",
    "cost",
    "nothing",
    "too",
}
# Greetings and conversational filler. They never name a product, and because every keyword must match
# the catalogue, leaving them in would turn "hello there" or "can you get me headphones" into a failed search.
CONVERSATIONAL = {
    "hello",
    "hi",
    "hey",
    "hiya",
    "howdy",
    "greetings",
    "there",
    "good",
    "morning",
    "afternoon",
    "evening",
    "thanks",
    "thank",
    "you",
    "cheers",
    "ok",
    "okay",
    "yes",
    "no",
    "so",
    "just",
    "how",
    "are",
    "is",
    "it",
    "what",
    "do",
    "does",
    "have",
    "has",
    "can",
    "could",
    "will",
    "get",
    "show",
    "looking",
    "look",
    "help",
    "anything",
    "any",
    "your",
    "we",
    "us",
    "our",
    "in",
    "on",
    "am",
    "m",
    "s",
    "d",
    "ll",
    "re",
    "ve",  # left over from contractions such as "I'm" and "I'd"
}
NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}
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
GEMINI_KEYWORD = re.compile(rf"[a-z0-9 -]{{1,{GEMINI_KEYWORD_LENGTH}}}")

# Plain-language explanations for the reason codes the Bank and Merchant return with an unsuccessful payment.
REJECTION_REASONS = {
    "insufficient_funds": "The bank declined the payment: there are not enough funds in the account.",
    "daily_limit_exceeded": (
        "The bank declined the payment: it would exceed the account's daily spending limit."
    ),
    "payment_limit_exceeded": "The bank declined the payment: it is over the account's single-payment limit.",
    "account_inactive": "The bank declined the payment: the account is not active.",
    "invalid_mandate": "The bank rejected the payment because the payment mandate was not valid.",
    "mandate_expired": "The bank rejected the payment because the payment mandate had expired.",
    "mandate_already_used": (
        "The bank rejected the payment because the payment mandate had already been used."
    ),
    "checkout_not_payable": "The Merchant could no longer accept payment for this checkout.",
    "checkout_terms_changed": "The Merchant rejected the order because the checkout terms changed.",
}


class ShoppingError(ServiceError):
    """A Shopping rule rejected an operation with a public code and message."""

    @classmethod
    def from_component(cls, exc: ServiceError) -> "ShoppingError":
        """Keep the code and message from a called Merchant or Wallet helper."""
        return cls(exc.status_code, exc.code, exc.detail)


class CheckoutAttemptError(Exception):
    """Carry a Merchant rejection outside the rolled-back checkout savepoint."""

    def __init__(self, cause: ServiceError, product_id: str, cart_id: str | None) -> None:
        super().__init__("Merchant checkout attempt failed")
        self.cause = cause
        self.product_id = product_id
        self.cart_id = cart_id


def include_explicit_keywords(keywords: list[str], extra: object) -> list[str]:
    """Append valid explicit terms in order and remove duplicates."""
    if isinstance(extra, list) and all(isinstance(word, str) for word in extra):
        return list(dict.fromkeys([*keywords, *(word.casefold().strip() for word in extra if word.strip())]))
    return keywords


def interpret(query: str, budget: Decimal, constraints: dict) -> dict:
    # Read the budget and quantity before stripping search filler.
    """Return product terms, budget and quantity; raise ShoppingError for an invalid explicit price cap."""
    text = query.casefold()
    amounts = (Decimal(match[1].replace(",", "")) for match in BUDGET.finditer(text))
    max_price = min([budget, *amounts])
    quantity_match = QUANTITY.match(text)
    quantity = DEFAULT_QUANTITY
    if quantity_match:
        word = quantity_match[1]
        quantity = int(word) if word.isdecimal() else NUMBERS[word]
        text = text[quantity_match.end() :]
    explicit_quantity = constraints.get("quantity")
    if type(explicit_quantity) is int:
        quantity = explicit_quantity
    ceiling = constraints.get("max_price")
    if ceiling is not None:
        try:
            value = Decimal(str(ceiling))
            if not value.is_finite() or value <= 0:
                raise InvalidOperation
            max_price = min(max_price, value)
        except InvalidOperation:
            raise ShoppingError(
                HTTPStatus.UNPROCESSABLE_ENTITY,
                "invalid_budget",
                "The explicit maximum price must be positive",
            ) from None
    words = re.findall(r"[a-z0-9]+", BUDGET.sub(" ", text))
    keywords = list(
        dict.fromkeys(
            word
            for word in words
            if not word.isdecimal()
            and word not in STOP_WORDS
            and word not in CONVERSATIONAL
            and word not in NUMBERS
        )
    )
    keywords = include_explicit_keywords(keywords, constraints.get("keywords"))
    return {
        "keywords": keywords,
        "max_price": money(max_price.quantize(PRICE_QUANTUM, rounding=ROUND_DOWN)),
        "quantity": quantity,
    }


def validated_gemini_terms(result: dict) -> tuple[list[str], Decimal | None, int] | None:
    """Return validated Gemini terms, price and quantity, or None for malformed output."""
    terms = result.get("keywords")
    if not isinstance(terms, list) or not 1 <= len(terms) <= GEMINI_MAX_TERMS:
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
            if (
                word not in STOP_WORDS
                and word not in CONVERSATIONAL
                and word not in NUMBERS
                and word not in keywords
            ):
                keywords.append(word)
    if not keywords:
        return None

    quantity = result.get("quantity")
    if quantity is None:
        quantity = DEFAULT_QUANTITY
    if type(quantity) is not int or not DEFAULT_QUANTITY <= quantity <= MAX_QUANTITY:
        return None

    ceiling = result.get("max_price")
    if ceiling is not None:
        if type(ceiling) not in (int, float, Decimal):
            return None
        ceiling = Decimal(str(ceiling))
        if not ceiling.is_finite() or ceiling <= 0:
            return None
    return keywords[:GEMINI_MAX_KEYWORDS], ceiling, quantity


@tool_span("interpret_request")
def understand(query: str, budget: Decimal, constraints: dict) -> dict:
    """Return Gemini or rules interpretation; raise ShoppingError for an invalid explicit cap."""
    rules = interpret(query, budget, constraints)
    redacted_query = query
    for key in sorted(configured_gemini_keys(), key=len, reverse=True):
        redacted_query = re.sub(re.escape(key), " ", redacted_query, flags=re.IGNORECASE)
    metadata = {}
    if redacted_query != query:
        metadata["redacted_query"] = redacted_query.strip()
        rules["keywords"] = interpret(redacted_query, budget, constraints)["keywords"]
    failures: list[str] = []
    routes: list[str] = []
    result = gemini_interpret(query, budget, on_failure=failures.append, on_route=routes.append)
    if routes:
        metadata["llm_route"] = routes[0]
    if result is not None:
        terms = validated_gemini_terms(result)
        if terms is not None:
            keywords, ceiling, quantity = terms
            max_price = Decimal(rules["max_price"])
            if ceiling is not None:
                max_price = min(max_price, ceiling)
            explicit_quantity = constraints.get("quantity")
            if type(explicit_quantity) is int:
                quantity = explicit_quantity
            return {
                "keywords": include_explicit_keywords(keywords, constraints.get("keywords")),
                "max_price": money(max_price.quantize(PRICE_QUANTUM, rounding=ROUND_DOWN)),
                "quantity": quantity,
                "interpreted_by": GEMINI_PROVIDER,
                **metadata,
            }
        failures.append(INVALID_GEMINI_RESPONSE)
    # A denied or unusable Gemini response leaves the rules interpretation intact.
    understood = {**rules, "interpreted_by": RULES_SOURCE, **metadata}
    if failures:
        understood["fallback_reason"] = failures[0]
    return understood


def get_session(db: Session, session_id: str, lock: bool = False) -> ShoppingSession:
    """Load a session by ID, optionally locking it; raise ShoppingError if it is missing."""
    session = db.get(ShoppingSession, session_id, with_for_update=lock)
    if session is None:
        raise ShoppingError(HTTPStatus.NOT_FOUND, "session_not_found", "Shopping session not found")
    return session


def session_request(db: Session, session: ShoppingSession) -> ShoppingRequest:
    """Load the saved request for a session or raise ShoppingError when the row is missing."""
    row = db.scalar(select(ShoppingRequest).where(ShoppingRequest.session_id == session.id))
    if row is None:
        raise ShoppingError(HTTPStatus.NOT_FOUND, "session_request_not_found", "Shopping request not found")
    return row


def progress(db: Session, session: ShoppingSession, step: str, message: str) -> None:
    """Queue a timeline entry for the session in the caller's transaction."""
    db.add(SessionProgress(id=uid("progress"), session_id=session.id, step=step, message=message))


def audit_session_failure(trace: str, code: str) -> None:
    """Persist a failed session creation by trace and reason in a separate transaction."""
    with SessionLocal.begin() as db:
        audit(db, SHOPPING_COMPONENT, SESSION_CREATED_EVENT, "failure", trace, {"reason": code})


def create_session(
    db: Session,
    session_id: str,
    trace: str,
    shopper_id: str,
    query: str,
    budget: Decimal,
    constraints: dict,
    understanding: dict,
) -> dict:
    """Save a shopper request and return its initial session and interpreted constraints.

    Raise ShoppingError if the supplied trace already belongs to a session."""
    if db.scalar(select(ShoppingSession.id).where(ShoppingSession.trace_id == trace)):
        raise ShoppingError(
            HTTPStatus.CONFLICT, "trace_in_use", "This trace already belongs to a shopping session"
        )
    understood = {field: understanding[field] for field in ("keywords", "max_price", "quantity")}
    source = {
        field: understanding[field]
        for field in ("interpreted_by", "fallback_reason", "llm_route")
        if field in understanding
    }
    query = understanding.get("redacted_query", query)
    unclear = (
        not understood["keywords"]
        or not DEFAULT_QUANTITY <= understood["quantity"] <= MAX_QUANTITY
        or Decimal(understood["max_price"]) <= 0
    )
    session = ShoppingSession(
        id=session_id,
        shopper_id=shopper_id,
        trace_id=trace,
        budget=budget,
        status=(SessionStatus.CLARIFICATION_REQUIRED if unclear else SessionStatus.OFFERS_READY).value,
    )
    db.add(session)
    db.flush()
    settings = {"input": constraints, "understood": understood}
    if source["interpreted_by"] == GEMINI_PROVIDER:
        settings["interpreted_by"] = GEMINI_PROVIDER
    db.add(
        ShoppingRequest(
            id=uid("request"), session_id=session.id, query=query, constraints_json=json.dumps(settings)
        )
    )
    audit(
        db, SHOPPING_COMPONENT, SESSION_CREATED_EVENT, "success", trace, {"session_id": session.id, **source}
    )
    response = {
        "id": session.id,
        "trace_id": trace,
        "status": session.status,
        "query": query,
        "budget": money(budget),
        "currency": DEFAULT_CURRENCY,
        "understood": understood,
        **source,
    }
    if unclear:
        clarification = (
            f"Specify a product, a positive budget, and a quantity from {DEFAULT_QUANTITY} to {MAX_QUANTITY}."
        )
        response["clarification"] = clarification
        progress(db, session, SessionStatus.CLARIFICATION_REQUIRED.value, clarification)
        audit(
            db,
            SHOPPING_COMPONENT,
            "shopping.request.clarification_requested",
            "pending",
            trace,
            {"session_id": session.id},
        )
    return response


def record_agent_identity(db: Session, caller: str, auth: str, trace: str) -> dict:
    """Audit a verified caller and return their authentication method and the configured AgentID mode."""
    audit(db, caller, "agent.identity.verified", "success", trace, {"auth": auth})
    return {"caller": caller, "auth": auth, "mode": agent_identity.settings().mode}


def list_sessions(db: Session) -> list[dict]:
    """Return session summaries in reverse creation order."""
    return [
        {
            "id": row.id,
            "trace_id": row.trace_id,
            "status": row.status,
            "budget": money(row.budget),
            "currency": row.currency,
            "created_at": timestamp(row.created_at),
        }
        for row in db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc()))
    ]


def understood_request(settings: dict, row: ShoppingRequest, session: ShoppingSession) -> dict:
    """Return stored search terms or interpret the original constraints on older sessions."""
    if "understood" in settings:
        return settings["understood"]
    # Sessions created before the contract kept only the original constraints.
    request = SessionCreate(
        shopper_id=session.shopper_id, query=row.query, budget=session.budget, constraints=settings
    )
    return interpret(request.query, request.budget, request.constraints)


def record_handoff(db: Session, session: ShoppingSession, checkout_id: str) -> None:
    """Save a new checkout handoff; raise ShoppingError if the request row is missing."""
    row = session_request(db, session)
    settings = json.loads(row.constraints_json)
    if settings.get("checkout_id") != checkout_id:
        row.constraints_json = json.dumps(
            {
                **settings,
                "understood": understood_request(settings, row, session),
                "checkout_id": checkout_id,
            }
        )
        session.status = SessionStatus.AWAITING_WALLET_APPROVAL.value
        progress(db, session, "wallet_handoff", "Merchant-signed checkout sent to Secure Wallet")


def get_offers(db: Session, session: ShoppingSession) -> list[dict]:
    """Return Merchant-ranked offers for the session under its per-unit price cap.

    Return an empty list for a request needing clarification, or raise ShoppingError for a missing request."""
    if session.status == SessionStatus.CLARIFICATION_REQUIRED:
        return []
    row = session_request(db, session)
    settings = json.loads(row.constraints_json)
    understood = understood_request(settings, row, session)
    if not understood["keywords"] or not DEFAULT_QUANTITY <= understood["quantity"] <= MAX_QUANTITY:
        return []
    cap = Decimal(understood["max_price"]) / understood["quantity"]
    matches = catalogue(db, understood["keywords"], cap)
    audit_details = {"session_id": session.id}
    if settings.get("interpreted_by") == GEMINI_PROVIDER:
        audit_details["keyword_source"] = GEMINI_PROVIDER
        if not matches:
            # Use the same per-unit cap when falling back to the original query.
            request = SessionCreate(
                shopper_id=session.shopper_id,
                query=row.query,
                budget=session.budget,
                constraints=settings["input"],
            )
            rules = interpret(request.query, request.budget, request.constraints)
            if rules["keywords"]:
                rule_matches = catalogue(db, rules["keywords"], cap)
                if rule_matches:
                    matches = rule_matches
                    audit_details["keyword_source"] = RULES_FALLBACK_SOURCE
    audit(
        db,
        SHOPPING_COMPONENT,
        "shopping.catalogue.searched",
        "success",
        session.trace_id,
        {**audit_details, "offers": len(matches)},
    )
    progress(db, session, "catalogue_search", f"Merchant catalogue returned {len(matches)} matching offers")
    return [
        {
            "product_id": match["id"],
            **{
                field: match[field]
                for field in ("name", "price", "currency", "stock", "category", "image_url")
            },
        }
        for match in matches
    ]


def select_offer(db: Session, session: ShoppingSession, product_id: str, quantity: int) -> dict:
    """Turn a product ID and quantity into a signed checkout and a Wallet review.

    Raise ShoppingError if the request cannot advance or CheckoutAttemptError if Merchant creation fails.
    The caller owns the surrounding transaction."""
    # Wallet also imports this module, so import it here to avoid a circular import.
    from .wallet_service import create_review, needs_fresh_review

    if session.status == SessionStatus.CLARIFICATION_REQUIRED:
        raise ShoppingError(
            HTTPStatus.CONFLICT,
            SessionStatus.CLARIFICATION_REQUIRED.value,
            "Clarify the shopping request before creating a checkout",
        )
    row = session_request(db, session)
    settings = json.loads(row.constraints_json)
    understood = understood_request(settings, row, session)
    prior = settings.get("checkout_id")
    fresh = bool(prior and needs_fresh_review(db, prior))
    cart = None
    try:
        with db.begin_nested():
            selection = CartSelection(product_id=product_id, quantity=quantity)
            cart = update_cart(
                db,
                session.id,
                selection.product_id,
                selection.quantity,
                session.trace_id,
                Decimal(understood["max_price"]),
            )
            snapshot, _created = create_snapshot(db, cart["cart_id"], session.trace_id, fresh=fresh)
    except ServiceError as exc:
        raise CheckoutAttemptError(exc, product_id, cart["cart_id"] if cart is not None else None) from exc
    terms = snapshot_payload(snapshot)
    evidence = {
        "checkout_id": snapshot.id,
        "checkout_hash": snapshot.checkout_hash,
        "currency": terms["currency"],
    }
    try:
        review = ReviewCreation(
            checkout_id=snapshot.id,
            checkout_jwt=snapshot.checkout_jwt,
            session_id=session.id,
            mandate_content={
                "checkout": {**evidence, "total": terms["total"]},
                "payment": {**evidence, "merchant_id": snapshot.merchant_id, "amount": terms["total"]},
            },
        )
        create_review(
            db,
            review.checkout_id,
            review.checkout_jwt,
            review.session_id,
            review.mandate_content.model_dump(),
            session.trace_id,
            cart["cart_id"],
        )
    except ServiceError as exc:
        raise ShoppingError.from_component(exc) from exc
    record_handoff(db, session, snapshot.id)
    return {
        "cart_id": cart["cart_id"],
        **{field: terms[field] for field in ("checkout_id", "checkout_jwt", "expires_at")},
    }


def handle_mandates(
    db: Session, session: ShoppingSession, checkout_id: str, decision: str, checkout_mandate: dict | None
) -> dict:
    """Apply a Wallet decision for the session's current checkout and return the verification result.

    Verify the supplied signed evidence only for approval. Raise ShoppingError for a missing request
    or a Merchant error while resolving the checkout."""
    with agent_span("mandates", session.id, session.trace_id), tool_span("submit_mandates"):
        row = session_request(db, session)
        if json.loads(row.constraints_json).get("checkout_id") != checkout_id:
            return {"accepted": False, "result": MANDATE_REJECTED, "reason": "checkout_not_current"}
        if decision == ReviewStatus.APPROVED:
            try:
                evidence = CheckoutVerification(checkout_id=checkout_id, checkout_mandate=checkout_mandate)
                response = verification(
                    db, evidence.checkout_id, evidence.checkout_mandate.model_dump(), session.trace_id
                )
            except ServiceError as exc:
                raise ShoppingError.from_component(exc) from exc
        else:
            response = {"result": decision}
        outcome = response["result"]
        if session.status != SessionStatus.COMPLETED:
            next_status = STATUS_AFTER_MANDATE[outcome].value
            if session.status != next_status:
                session.status = next_status
                progress(db, session, f"checkout_{outcome}", f"Checkout decision: {outcome}")
        return {"accepted": outcome == MANDATE_ACCEPTED, **response}


def rejection_message(reason: str | None) -> str:
    """Return the shopper-facing explanation for a Bank or Merchant rejection code."""
    if reason in REJECTION_REASONS:
        return REJECTION_REASONS[reason]
    return f"Payment or order rejected (reason: {reason})." if reason else "Payment or order rejected."


def payment_outcome(db: Session, session: ShoppingSession, result: dict) -> None:
    """Update the session and its timeline when the payment result changes the status."""
    next_status = (
        SessionStatus.COMPLETED
        if result["status"] == OrderStatus.COMPLETED
        else SessionStatus.PAYMENT_REJECTED
    ).value
    if session.status != next_status:
        session.status = next_status
        message = (
            "Order completed"
            if next_status == SessionStatus.COMPLETED
            else rejection_message(result.get("reason"))
        )
        progress(db, session, next_status, message)


def get_progress(db: Session, session_id: str) -> list[dict]:
    """Return the saved session timeline in creation order."""
    rows = db.scalars(
        select(SessionProgress)
        .where(SessionProgress.session_id == session_id)
        .order_by(SessionProgress.created_at)
    )
    return [
        {"step": row.step, "message": row.message, "created_at": timestamp(row.created_at)} for row in rows
    ]
