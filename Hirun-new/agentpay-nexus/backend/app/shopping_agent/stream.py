"""Live progress (UML ProgressStream), sent as Server-Sent Events.

One "progress" event per new step (with an id, so a reconnecting browser resumes with Last-Event-ID), a "status"
event when the session status changes, then "end" once the purchase is completed, or "timeout".
"""
from __future__ import annotations

import json
import time
from collections.abc import Iterator

from ..database import SessionLocal
from ..models import ShoppingSession
from .progress import timeline

STREAM_POLL_SECONDS = 0.5
STREAM_KEEPALIVE_SECONDS = 15
STREAM_END_STATUSES = {"completed"}


def sse(event: str, data: dict, event_id: int | None = None) -> str:
    head = f"id: {event_id}\n" if event_id is not None else ""
    return f"{head}event: {event}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n"


def session_exists(session_id: str) -> bool:
    with SessionLocal() as db:
        return db.get(ShoppingSession, session_id) is not None


def progress_events(session_id: str, start: int, timeout: int) -> Iterator[str]:
    """Checks the database every 0.5 s (its own session, so it works on SQLite and PostgreSQL without a broker)."""
    sent, status, deadline = start, None, time.monotonic() + timeout
    last_write = time.monotonic()
    yield "retry: 3000\n\n"  # browsers reconnect after 3 s if the connection drops
    while True:
        with SessionLocal() as db:
            session = db.get(ShoppingSession, session_id)
            rows = timeline(db, session_id)
        for index, row in enumerate(rows[sent:], start=sent + 1):
            yield sse("progress", row, index)
            last_write = time.monotonic()
        sent = max(sent, len(rows))
        if session is None:
            yield sse("end", {"status": "deleted"})
            return
        if session.status != status:
            status = session.status
            yield sse("status", {"status": status, "steps": sent})
            last_write = time.monotonic()
        if status in STREAM_END_STATUSES:
            yield sse("end", {"status": status})
            return
        if time.monotonic() >= deadline:
            yield sse("timeout", {"status": status})
            return
        if time.monotonic() - last_write >= STREAM_KEEPALIVE_SECONDS:
            yield ": keep-alive\n\n"  # comment line keeps proxies from closing an idle stream
            last_write = time.monotonic()
        time.sleep(STREAM_POLL_SECONDS)
