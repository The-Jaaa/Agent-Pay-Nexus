"""Implement Audit event queries, component health, and demo administration."""

import asyncio
import json
import logging
from collections.abc import Callable
from http import HTTPStatus

from sqlalchemy import delete, literal_column, select
from sqlalchemy.orm import Session

from ..common import audit
from ..constants import MAX_IDENTIFIER_LENGTH
from ..contracts import timestamp
from ..demo_data import (
    DEFAULT_SCENARIO,
    DEMO_ACCOUNT_ID,
    DEMO_PRODUCT_ID,
    SCENARIOS,
    clear_all_component_data,
    seed,
)
from ..models import Account, AuditEvent, Product
from ..observability import EVENTS, MODULE_PROBES, OUTCOMES, component_status

AUDIT_COMPONENT = "audit"
ADMIN_RESET = "admin.reset"
ADMIN_PREPARE = "admin.prepare"
ADMIN_SCENARIO_PREPARED = "admin.scenario.prepared"
AUDIT_SUCCESS = "success"
HEALTH_UNAVAILABLE = "unavailable"
DEFAULT_EVENT_LIMIT = 100
MIN_EVENT_LIMIT = 1
MAX_EVENT_LIMIT = 500
MILLISECONDS_PER_SECOND = 1000

logger = logging.getLogger(__name__)


class AuditError(Exception):
    """Carry a status, stable error code, and public detail to the HTTP boundary."""

    def __init__(self, status_code: int, code: str, detail: str):
        """Initialize the status, code, and detail for a rejected operation."""
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail


def record_event(
    db: Session,
    *,
    caller: str,
    component: str,
    event_type: str,
    outcome: str,
    trace_id: str,
    header_trace_id: str | None,
    details: dict,
    transaction_id: str | None,
) -> dict[str, bool]:
    """Stage a caller's correlated event and return acceptance, or raise AuditError for invalid evidence."""
    if caller != component:
        raise AuditError(
            HTTPStatus.FORBIDDEN, "forbidden_caller", "Audit component must match the authenticated caller"
        )
    if header_trace_id != trace_id:
        raise AuditError(
            HTTPStatus.UNPROCESSABLE_ENTITY, "trace_mismatch", "Audit trace must match the X-Trace-Id header"
        )
    if outcome not in OUTCOMES or event_type not in EVENTS.get(component, ()):
        raise AuditError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "invalid_audit_event",
            "Event type or outcome is not allowlisted for this component",
        )
    # The shared writer redacts nested fields and known secrets before staging the event.
    audit(db, component, event_type, outcome, trace_id, details, transaction_id)
    return {"accepted": True}


def list_events(
    db: Session,
    *,
    trace_id: str | None = None,
    transaction_id: str | None = None,
    component: str | None = None,
    outcome: str | None = None,
    limit: int = DEFAULT_EVENT_LIMIT,
) -> list[dict]:
    """Return the newest events matching all filters. Pass a trace ID for its timeline.

    Raise AuditError for an invalid identifier, component, outcome, or limit.
    """
    if not MIN_EVENT_LIMIT <= limit <= MAX_EVENT_LIMIT:
        raise AuditError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "invalid_input",
            f"Limit must be between {MIN_EVENT_LIMIT} and {MAX_EVENT_LIMIT}",
        )
    if component is not None and component not in EVENTS:
        raise AuditError(HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_input", "Unknown audit component filter")
    if outcome is not None and outcome not in OUTCOMES:
        raise AuditError(HTTPStatus.UNPROCESSABLE_ENTITY, "invalid_input", "Unknown audit outcome filter")

    for label, identifier in (("Trace ID", trace_id), ("Transaction ID", transaction_id)):
        if identifier is not None and (
            not identifier.strip() or not identifier.isprintable() or len(identifier) > MAX_IDENTIFIER_LENGTH
        ):
            raise AuditError(
                HTTPStatus.UNPROCESSABLE_ENTITY,
                "invalid_input",
                f"{label} must be printable and contain 1 to {MAX_IDENTIFIER_LENGTH} characters",
            )

    filters = (
        (AuditEvent.trace_id, trace_id),
        (AuditEvent.transaction_id, transaction_id),
        (AuditEvent.component, component),
        (AuditEvent.outcome, outcome),
    )
    statement = select(AuditEvent).where(*(column == value for column, value in filters if value is not None))
    if db.get_bind(mapper=AuditEvent).dialect.name == "sqlite":
        # SQLite row IDs track insertion order even when different sessions' timestamps overlap.
        statement = statement.order_by(literal_column("audit_events.rowid").desc())
    else:
        statement = statement.order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
    return [
        {
            "id": event.id,
            "trace_id": event.trace_id,
            "transaction_id": event.transaction_id,
            "component": event.component,
            "event_type": event.event_type,
            "outcome": event.outcome,
            "details": json.loads(event.details_json),
            "created_at": timestamp(event.created_at),
        }
        for event in db.scalars(statement.limit(limit))
    ]


async def health_summary(probe: Callable[[str], dict], timeout: float) -> dict[str, dict]:
    """Run the supplied probes concurrently and return health and owner for each component."""

    async def check_component(component: str, owner: str) -> tuple[str, dict]:
        """Return one component's health, reporting a timed-out probe as unavailable."""
        try:
            result = await asyncio.wait_for(asyncio.to_thread(probe, component), timeout=timeout)
        except TimeoutError:
            logger.warning("Health probe timed out for %s", component)
            result = {
                "status": HEALTH_UNAVAILABLE,
                "response_time_ms": round(timeout * MILLISECONDS_PER_SECOND),
            }
        return component, {**result, "owner": owner}

    return dict(
        await asyncio.gather(
            *(check_component(component, owner) for component, (_, owner) in MODULE_PROBES.items())
        )
    )


def _require_component(component: str) -> None:
    """Raise AuditError if the requested component is outside the demo's supported set."""
    if component not in MODULE_PROBES:
        raise AuditError(HTTPStatus.NOT_FOUND, "not_found", "Unknown component")


def component_health(component: str) -> dict:
    """Return the requested component's database health or raise AuditError if unknown."""
    _require_component(component)
    return component_status(component)


def reset_component(db: Session, component: str, trace_id: str) -> dict:
    """Reset a supported component, returning the cascade; raise AuditError for an unknown component."""
    _require_component(component)
    cascaded_components = []
    if component == AUDIT_COMPONENT:
        db.execute(delete(AuditEvent))
    else:
        # Demo entities share a referential chain, so resetting one workflow component clears the chain.
        clear_all_component_data(db)
        seed(db)
        cascaded_components = sorted(MODULE_PROBES.keys() - {component})
    audit(db, AUDIT_COMPONENT, ADMIN_RESET, AUDIT_SUCCESS, trace_id, {"component": component})
    return {"component": component, "reset": True, "cascaded_components": cascaded_components}


def prepare_component_data(db: Session, component: str, trace_id: str) -> dict:
    """Seed missing fixtures and return readiness; raise AuditError for an unknown component."""
    _require_component(component)
    seed(db)
    audit(db, AUDIT_COMPONENT, ADMIN_PREPARE, AUDIT_SUCCESS, trace_id, {"component": component})
    return {"component": component, "sample_data_ready": True}


def reset_all(db: Session, trace_id: str) -> dict:
    """Clear demo data and return the reset result, staging the reset event in the caller's session."""
    clear_all_component_data(db)
    # Seeding restores the happy-path fixtures for scenario A, even after another preset changed them.
    seed(db)
    audit(db, AUDIT_COMPONENT, ADMIN_RESET, AUDIT_SUCCESS, trace_id, {"component": "all"})
    return {"reset": True, "scenario": f"{DEFAULT_SCENARIO}-happy-path-ready"}


def prepare_scenario(db: Session, code: str, trace_id: str) -> dict:
    """Apply a preset and return its label, or raise AuditError for an unknown preset or missing fixtures."""
    scenario = SCENARIOS.get(code)
    if scenario is None:
        raise AuditError(HTTPStatus.NOT_FOUND, "not_found", "Scenario must be A–G")
    account = db.get(Account, DEMO_ACCOUNT_ID)
    product = db.get(Product, DEMO_PRODUCT_ID)
    if account is None or product is None:
        raise AuditError(HTTPStatus.NOT_FOUND, "not_found", "Demo account or product is missing")
    account.balance = scenario.balance
    account.payment_limit = scenario.payment_limit
    account.daily_limit = scenario.daily_limit
    product.stock = scenario.stock
    audit(db, AUDIT_COMPONENT, ADMIN_SCENARIO_PREPARED, AUDIT_SUCCESS, trace_id, {"scenario": code})
    return {"scenario": code, "label": scenario.label, "prepared": True}
