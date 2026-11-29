"""What the Shopping Agent needs from the other components (UML: <<interface>> MerchantCatalogue).

The agent never imports the other components' code directly. app/main.py connects the real functions at start-up
with connect(); tests or a future separate deployment could connect other implementations (for example HTTP clients
to separately deployed Merchant and Wallet services) without changing the agent.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Callable

from sqlalchemy.orm import Session

from ..models import Checkout, Mandate, Product


@dataclass(frozen=True)
class Collaborators:
    # Merchant (Dahamsa)
    search_catalogue: Callable[[Session, list[str], Decimal | None], list[Product]]
    product_view: Callable[[Product], dict]
    verify_checkout_mandate: Callable[[Session, Checkout, Mandate], tuple[bool, str | None]]
    # Secure Wallet (Seneviratne)
    mandate_view: Callable[[Session, Mandate], dict]
    # Audit (Udeshika): audit(db, component, event_type, outcome, trace_id, details, transaction_id=, actor_id=, session_id=)
    audit: Callable[..., None]


_collaborators: Collaborators | None = None


def connect(collaborators: Collaborators) -> None:
    global _collaborators
    _collaborators = collaborators


def components() -> Collaborators:
    if _collaborators is None:
        raise RuntimeError("Shopping Agent is not connected to the other components; call shopping_agent.connect() at start-up")
    return _collaborators
