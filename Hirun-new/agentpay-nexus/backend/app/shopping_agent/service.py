"""Shopping Agent (Jayalath): the ShoppingAgent class from the UML class diagram.

One instance works within one database session (one API request). It reads the shopper's request, searches the
Merchant catalogue through the MerchantCatalogue interface, ranks offers, refines the search on follow-ups,
prepares AP2 mandate content and relays the user-authorized CheckoutMandate to the Merchant.
It raises AgentError for refusals; the router turns them into HTTP responses.
"""
from __future__ import annotations

import json
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..common import SCHEMA_VERSION, as_float, aware, iso, money, uid
from ..models import Checkout, Mandate, Product, ShoppingRequest, ShoppingSession
from ..security import decode_checkout_jwt, digest
from .intent import Intent, describe, parse_followup, rank_offers
from .llm_intent import read_request
from .ports import components
from .progress import add_progress, timeline, trace_for_checkout

COMPONENT = "shopping-agent"
REFINABLE_STATUSES = {"offers_ready", "no_matches"}
UNCLEAR_REQUEST = "Please describe the product you want (for example: 'wireless headphones')."


class AgentError(Exception):
    """A request the agent refuses: status_code follows HTTP (404 not found, 409 conflict, 422 unclear)."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ShoppingAgent:
    def __init__(self, db: Session):
        self.db = db
        self.others = components()

    # --- Understanding the request -------------------------------------------------------------------------------
    @staticmethod
    def interpret_intent(query: str, constraints: dict) -> tuple[Intent, dict]:
        """Product words, price limits, sort order and quantity. Read by Claude when AGENT_LLM=anthropic
        (llm_intent.py), otherwise, or if the AI is unavailable, by the rules in intent.py."""
        reading = read_request(query)
        return reading.intent, {**constraints, **reading.intent.as_constraints(), "interpreter": reading.interpreter, "interpreter_note": reading.note}

    # --- Searching and ranking -----------------------------------------------------------------------------------
    def search_products(self, intent: Intent, budget: Decimal) -> tuple[list[tuple[Product, list[str]]], dict | None]:
        """Ask the Merchant catalogue (its existing search, unchanged), then apply the price limits, quantity, skipped
        offers and ranking. When nothing fits, work out the closest thing to suggest."""
        search = self.others.search_catalogue
        limit = min(budget, intent.max_price) if intent.max_price is not None else budget
        candidates = search(self.db, intent.search_words, None)
        ranked = rank_offers(candidates, intent, limit)
        if ranked or not intent.terms:
            return ranked, None
        relaxed = Intent(keywords=intent.keywords, terms=intent.terms, quantity=intent.quantity, required=intent.required)
        wider = rank_offers(candidates, relaxed, Decimal("1e12"))
        if wider:
            cheapest = min((product for product, _ in wider), key=lambda product: product.price)
            return [], {"reason": "closest_match", "product_id": cheapest.id, "name": cheapest.name, "unit_price": as_float(cheapest.price),
                        "budget_needed": as_float(cheapest.price * intent.quantity)}
        examples = [product.name for product in search(self.db, [], None)[:3]]
        return [], {"reason": "not_sold", "examples": examples}

    def _result(self, session: ShoppingSession, intent: Intent, ranked: list, suggestion: dict | None, query: str) -> dict:
        product_view = self.others.product_view
        return {
            "id": session.id, "trace_id": session.trace_id, "status": session.status, "budget": as_float(session.budget),
            "query": query, "constraints": json.loads(session.constraints_json), "quantity": intent.quantity,
            "understood": describe(intent, session.budget), "total_matches": len(ranked), "suggestion": suggestion,
            "products": [{**product_view(product), "matched": matched} for product, matched in ranked],
        }

    def _record_search(self, session: ShoppingSession, intent: Intent, ranked: list, step: str, prefix: str = "") -> None:
        session.status = "offers_ready" if ranked else "no_matches"
        if ranked:
            add_progress(self.db, session, step, f"{prefix}{len(ranked)} matching product(s) found ({describe(intent, session.budget)})")
        else:
            add_progress(self.db, session, "no_matches", f"{prefix}No catalogue item matches ({describe(intent, session.budget)}); refine the request")

    # --- Conversation ----------------------------------------------------------------------------------------------
    def start_session(self, shopper_id: str, query: str, budget: Decimal, constraints: dict) -> dict:
        audit = self.others.audit
        intent, interpreted = self.interpret_intent(query, constraints)
        if not intent.keywords:
            audit(self.db, COMPONENT, "shopping.request.unclear", "rejected", uid("trace"), {"query": query}, actor_id=shopper_id)
            self.db.commit()
            raise AgentError(422, UNCLEAR_REQUEST)
        session = ShoppingSession(
            id=uid("session"), shopper_id=shopper_id, trace_id=uid("trace"), budget=budget, status="searching",
            original_intent=query, constraints_json=json.dumps(interpreted, sort_keys=True),
        )
        self.db.add(session)
        self.db.flush()
        self.db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=query, constraints_json=json.dumps(interpreted, sort_keys=True)))
        audit(self.db, COMPONENT, "shopping.request.captured", "success", session.trace_id, {"budget": str(budget), **intent.as_constraints()}, actor_id=shopper_id, session_id=session.id)
        ranked, suggestion = self.search_products(intent, budget)
        self._record_search(session, intent, ranked, "catalogue_search")
        audit(self.db, COMPONENT, "shopping.progress.updated", "success", session.trace_id, {"status": session.status, "matches": len(ranked)}, session_id=session.id)
        self.db.commit()
        return self._result(session, intent, ranked, suggestion, query)

    def refine(self, session_id: str, message: str) -> dict:
        """A follow-up refines the last search. Returns refined=false when the message is a new request instead,
        so the client starts a new session."""
        session = self.db.get(ShoppingSession, session_id)
        if not session:
            raise AgentError(404, "Shopping session not found")
        if session.status not in REFINABLE_STATUSES:
            raise AgentError(409, "This request has already moved to checkout; start a new request")
        stored = json.loads(session.constraints_json)
        current = Intent.from_constraints(stored)
        shown, _ = self.search_products(current, session.budget)
        top = (shown[0][0].id, shown[0][0].price) if shown else None
        refined = parse_followup(message, current, top)
        if refined is None:
            return {"refined": False}
        session.constraints_json = json.dumps({**stored, **refined.as_constraints()}, sort_keys=True)
        self.db.add(ShoppingRequest(id=uid("request"), session_id=session.id, query=message, constraints_json=session.constraints_json))
        ranked, suggestion = self.search_products(refined, session.budget)
        self._record_search(session, refined, ranked, "refined", f'Refined with "{message}": ')
        self.others.audit(self.db, COMPONENT, "shopping.request.refined", "success", session.trace_id,
                          {"message": message, **refined.as_constraints(), "matches": len(ranked)}, actor_id=session.shopper_id, session_id=session.id)
        self.db.commit()
        return {"refined": True, **self._result(session, refined, ranked, suggestion, message)}

    def list_sessions(self, limit: int = 50) -> list[dict]:
        """The newest sessions first. Limited, so the response stays small however many sessions exist (NFR-04)."""
        rows = self.db.scalars(select(ShoppingSession).order_by(ShoppingSession.created_at.desc()).limit(limit)).all()
        return [{"id": row.id, "trace_id": row.trace_id, "status": row.status, "budget": as_float(row.budget), "original_intent": row.original_intent,
                 "constraints": json.loads(row.constraints_json or "{}"), "created_at": iso(row.created_at)} for row in rows]

    def progress(self, session_id: str) -> list[dict]:
        return timeline(self.db, session_id)

    # --- AP2 mandates ----------------------------------------------------------------------------------------------
    def prepare_mandate_contents(self, checkout: Checkout) -> list[Mandate]:
        """Assemble unsigned CheckoutMandate and PaymentMandate content from the Merchant's Checkout JWT (once)."""
        existing = self.db.scalars(select(Mandate).where(Mandate.checkout_id == checkout.id).order_by(Mandate.created_at)).all()
        if existing:
            return list(existing)
        evidence = decode_checkout_jwt(checkout.checkout_jwt) or {}
        expires = aware(checkout.expires_at)
        checkout_content = {
            "schema_version": SCHEMA_VERSION, "type": "CheckoutMandate", "checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash,
            "merchant_id": checkout.merchant_id, "items": evidence.get("items", []), "total": money(checkout.total), "currency": checkout.currency,
            "expires_at": expires.isoformat(),
        }
        checkout_mandate = Mandate(id=uid("mandate"), mandate_type="CheckoutMandate", checkout_id=checkout.id, checkout_hash=checkout.checkout_hash, expires_at=expires, status="prepared", payload_json=json.dumps(checkout_content, sort_keys=True), payload_hash=digest(checkout_content))
        payment_content = {
            "schema_version": SCHEMA_VERSION, "type": "PaymentMandate", "checkout_id": checkout.id, "checkout_hash": checkout.checkout_hash,
            "checkout_mandate_id": checkout_mandate.id, "merchant_id": checkout.merchant_id, "amount": money(checkout.total), "currency": checkout.currency,
            "expires_at": expires.isoformat(),
        }
        payment_mandate = Mandate(id=uid("mandate"), mandate_type="PaymentMandate", checkout_id=checkout.id, checkout_hash=checkout.checkout_hash, expires_at=expires, status="prepared", payload_json=json.dumps(payment_content, sort_keys=True), payload_hash=digest(payment_content))
        self.db.add_all([checkout_mandate, payment_mandate])
        return [checkout_mandate, payment_mandate]

    def request_review(self, checkout_id: str) -> dict:
        """Prepare mandate content and hand the checkout to the Wallet's Trusted Surface for review."""
        audit = self.others.audit
        checkout = self.db.get(Checkout, checkout_id)
        if not checkout:
            raise AgentError(404, "Checkout not found")
        if checkout.status != "pending_approval":
            raise AgentError(409, f"Checkout is {checkout.status}; mandate content can only be prepared for a pending review")
        if not decode_checkout_jwt(checkout.checkout_jwt):
            audit(self.db, COMPONENT, "mandate.content.prepared", "failure", trace_for_checkout(self.db, checkout), {"reason": "invalid_checkout_jwt"})
            self.db.commit()
            raise AgentError(409, "Merchant Checkout JWT is invalid")
        mandates = self.prepare_mandate_contents(checkout)
        session = self.db.get(ShoppingSession, checkout.session_id)
        add_progress(self.db, session, "wallet_handoff", "Shopping Agent prepared mandate content and requested Trusted Surface review")
        audit(self.db, COMPONENT, "mandate.content.prepared", "success", session.trace_id, {"checkout_id": checkout.id})
        self.db.commit()
        return {"checkout_id": checkout.id, "mandates": [self.others.mandate_view(self.db, row) for row in mandates]}

    def submit_checkout_mandate(self, checkout_id: str) -> dict:
        """Relay the user-authorized CheckoutMandate to the Merchant and report the result to the Wallet."""
        checkout = self.db.get(Checkout, checkout_id)
        if not checkout:
            raise AgentError(404, "Checkout not found")
        mandate = self.db.scalar(select(Mandate).where(Mandate.checkout_id == checkout.id, Mandate.mandate_type == "CheckoutMandate"))
        if not mandate or mandate.status not in {"user_authorized", "merchant_verified"}:
            raise AgentError(409, "No user-authorized CheckoutMandate is available")
        accepted, reason = self.others.verify_checkout_mandate(self.db, checkout, mandate)
        session = self.db.get(ShoppingSession, checkout.session_id)
        add_progress(self.db, session, "checkout_mandate", "Merchant accepted the CheckoutMandate" if accepted else f"Merchant rejected the CheckoutMandate: {reason}")
        self.others.audit(self.db, COMPONENT, "checkout_mandate.result.notified", "success" if accepted else "failure", session.trace_id, {"checkout_id": checkout.id, "reason": reason})
        self.db.commit()
        if not accepted:
            raise AgentError(409, f"CheckoutMandate rejected by Merchant: {reason}; a fresh review is required")
        return {"checkout_id": checkout.id, "checkout_mandate_id": mandate.id, "status": "accepted"}
