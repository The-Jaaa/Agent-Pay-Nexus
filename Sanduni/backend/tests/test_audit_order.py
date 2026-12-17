from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app import common
from app.database import SessionLocal
from app.main import app


FIXED_TIME = datetime(2030, 1, 1, tzinfo=timezone.utc)
ADMIN = {"X-Admin-Token": "test-admin"}


def test_audit_events_preserve_session_write_order_when_the_clock_ties(monkeypatch):
    monkeypatch.setattr(common, "now_utc", lambda: FIXED_TIME)
    trace_id = "trace_audit_session_order"
    event_types = ["admin.reset", "admin.prepare", "admin.scenario.prepared"]

    with TestClient(app) as client:
        with SessionLocal.begin() as db:
            for event_type in event_types:
                common.audit(db, "audit", event_type, "success", trace_id)
        response = client.get("/api/audit/events", params={"trace_id": trace_id}, headers=ADMIN)

    assert response.status_code == 200
    events = response.json()
    assert [event["event_type"] for event in events] == event_types[::-1]
    assert [event["created_at"] for event in events] == [
        "2030-01-01T00:00:00.000002Z",
        "2030-01-01T00:00:00.000001Z",
        "2030-01-01T00:00:00Z",
    ]


def test_audit_events_from_different_sessions_break_timestamp_ties_by_id(monkeypatch):
    monkeypatch.setattr(common, "now_utc", lambda: FIXED_TIME)
    event_ids = iter(("evt_a", "evt_b"))
    monkeypatch.setattr(common, "uid", lambda _prefix: next(event_ids))
    trace_id = "trace_audit_timestamp_tie"

    with TestClient(app) as client:
        for _ in range(2):
            with SessionLocal.begin() as db:
                common.audit(db, "audit", "admin.prepare", "success", trace_id)
        response = client.get("/api/audit/events", params={"trace_id": trace_id}, headers=ADMIN)

    assert response.status_code == 200
    events = response.json()
    assert [event["id"] for event in events] == ["evt_b", "evt_a"]
    assert [event["created_at"] for event in events] == ["2030-01-01T00:00:00Z"] * 2
