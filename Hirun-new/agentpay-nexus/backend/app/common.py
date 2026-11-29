"""Small helpers shared by every component (ids, money and time formatting, the AP2 schema version)."""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

SCHEMA_VERSION = "ap2-demo-0.1"


def uid(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def as_float(value) -> float:
    return float(value or 0)


def iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def money(value: Decimal) -> str:
    return str(Decimal(value).quantize(Decimal("0.01")))
