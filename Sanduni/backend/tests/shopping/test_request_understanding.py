import json
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.database import SessionLocal
from app.main import app
from app.models import ShoppingRequest
from app.routers.shopping import interpret
from app.schemas import SessionCreate


@pytest.mark.parametrize(
    ("query", "budget", "constraints", "keywords", "max_price", "quantity"),
    [
        ("One pair of headphones under 150 dollars", "200.00", {}, ["headphones"], "150.00", 1),
        ("2 headphones", "180.00", {}, ["headphones"], "180.00", 2),
        ("I would like wireless earbuds, max $150.75.", "200.00", {},
         ["wireless", "earbuds"], "150.75", 1),
        ("Please find me two USB headsets up to USD 200", "230.00", {},
         ["usb", "headsets"], "200.00", 2),
        ("2x HDMI cables below $1,100.50", "1200.00", {}, ["hdmi", "cables"], "1100.50", 2),
        ("I need a 4K monitor under $250", "150.00", {}, ["4k", "monitor"], "150.00", 1),
        ("Find headphones, budget of 140, max $120", "200.00", {}, ["headphones"], "120.00", 1),
        ("One Sony Sony speaker under 125 dollars", "180.00",
         {"quantity": 3, "max_price": "112.50", "keywords": [" BLUETOOTH ", "sony"]},
         ["sony", "speaker", "bluetooth"], "112.50", 3),
        ("hello there", "150.00", {}, [], "150.00", 1),
        ("Hi! Good morning, can you help?", "150.00", {}, [], "150.00", 1),
        ("Hey, I'm looking for headphones under $120", "150.00", {}, ["headphones"], "120.00", 1),
        ("Could you get me a garden hose", "150.00", {}, ["garden", "hose"], "150.00", 1),
    ],
)
def test_interpret_request(query, budget, constraints, keywords, max_price, quantity):
    body = SessionCreate(query=query, budget=budget, constraints=constraints)
    assert interpret(body) == {"keywords": keywords, "max_price": max_price, "quantity": quantity}


@pytest.fixture
def client():
    with TestClient(app) as api:
        yield api


def session_events(client, trace_id):
    response = client.get(
        "/api/audit/events",
        params={"trace_id": trace_id, "component": "shopping-agent"},
        headers={"X-Admin-Token": os.environ["ADMIN_TOKEN"]},
    )
    assert response.status_code == 200
    return response.json()


def test_session_returns_and_persists_understood_request(client):
    body = {"query": "Please find me two Sony headphones under $300", "budget": "260.00",
            "constraints": {"max_price": "250.00"}}
    response = client.post("/api/shopping/sessions", json=body)
    assert response.status_code == 201
    session = response.json()
    expected = {"keywords": ["sony", "headphones"], "max_price": "250.00", "quantity": 2}
    assert session["understood"] == expected
    assert session["budget"] == "260.00" and session["query"] == body["query"]
    with SessionLocal() as db:
        stored = db.scalar(select(ShoppingRequest).where(ShoppingRequest.session_id == session["id"]))
        assert json.loads(stored.constraints_json) == {"input": body["constraints"], "understood": expected}
    events = session_events(client, session["trace_id"])
    assert [(event["event_type"], event["outcome"]) for event in events] == [
        ("shopping.session.created", "success"),
    ]


def test_greeting_asks_for_clarification_instead_of_searching(client):
    response = client.post("/api/shopping/sessions", json={"query": "hello there", "budget": "150.00"})
    assert response.status_code == 201
    session = response.json()
    assert session["status"] == "clarification_required"
    assert session["understood"]["keywords"] == []
    assert session["clarification"].startswith("Specify a product")
    offers = client.get(f"/api/shopping/sessions/{session['id']}/offers",
                        headers={"X-Trace-Id": session["trace_id"]})
    assert offers.status_code == 200 and offers.json() == []


@pytest.mark.parametrize(
    ("body", "code"),
    [
        ({"query": "headphones", "budget": "0.00"}, "invalid_input"),
        ({"query": "headphones", "budget": "120.00", "constraints": {"max_price": "NaN"}}, "invalid_budget"),
    ],
)
def test_invalid_request_records_only_sanitized_failure(client, body, code):
    response = client.post("/api/shopping/sessions", json=body)
    assert response.status_code == 422
    assert response.json()["code"] == code
    events = session_events(client, response.headers["X-Trace-Id"])
    assert [(event["event_type"], event["outcome"], event["details"]) for event in events] == [
        ("shopping.session.created", "failure", {"reason": code}),
    ]


def test_duplicate_trace_records_failure_without_creating_second_session(client):
    body = {"query": "headphones", "budget": "150.00"}
    created = client.post("/api/shopping/sessions", json=body)
    assert created.status_code == 201
    trace_id = created.headers["X-Trace-Id"]
    duplicate = client.post("/api/shopping/sessions", json=body, headers={"X-Trace-Id": trace_id})
    assert duplicate.status_code == 409
    assert duplicate.json()["code"] == "trace_in_use"
    events = session_events(client, trace_id)
    assert [(event["event_type"], event["outcome"]) for event in events] == [
        ("shopping.session.created", "failure"),
        ("shopping.session.created", "success"),
    ]
