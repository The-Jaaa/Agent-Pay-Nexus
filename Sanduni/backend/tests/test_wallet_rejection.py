from fastapi.testclient import TestClient

from app.main import app


ADMIN = {"X-Admin-Token": "test-admin"}


def audit_events(client, trace):
    response = client.get("/api/audit/events", params={"trace_id": trace}, headers=ADMIN)
    assert response.status_code == 200, response.json()
    return response.json()


def test_wallet_rejection_withdraws_merchant_checkout_once():
    with TestClient(app) as client:
        assert client.post("/api/admin/reset-all", headers=ADMIN).status_code == 200
        created = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"})
        assert created.status_code == 201, created.json()
        session = created.json()
        trace_headers = {"X-Trace-Id": session["trace_id"]}
        selected = client.post(
            f"/api/shopping/sessions/{session['id']}/select",
            headers=trace_headers,
            json={"product_id": "product-sony", "quantity": 1},
        )
        assert selected.status_code == 200, selected.json()
        checkout_id = selected.json()["checkout_id"]
        reviews = client.get("/api/wallet/reviews")
        assert reviews.status_code == 200, reviews.json()
        review = next(row for row in reviews.json() if row["id"] == checkout_id)
        review_url = f"/api/wallet/reviews/{review['review_id']}"

        reason = "changed_mind"
        rejected = client.post(f"{review_url}/reject", headers=trace_headers, json={"reason": reason})
        assert rejected.status_code == 200, rejected.json()
        assert rejected.json() == {"checkout_id": checkout_id, "status": "rejected"}

        checkouts = client.get("/api/merchant/checkouts")
        assert checkouts.status_code == 200, checkouts.json()
        checkout = next(row for row in checkouts.json() if row["id"] == checkout_id)
        assert checkout["status"] == "rejected"

        sessions = client.get("/api/shopping/sessions")
        assert sessions.status_code == 200, sessions.json()
        current_session = next(row for row in sessions.json() if row["id"] == session["id"])
        assert current_session["status"] == "checkout_rejected"

        events = audit_events(client, session["trace_id"])
        merchant_event, = [event for event in events if event["event_type"] == "checkout.withdrawn"]
        wallet_event, = [event for event in events if event["event_type"] == "checkout.rejected"]
        assert merchant_event["component"] == "merchant"
        assert wallet_event["component"] == "secure-wallet"
        for event in (merchant_event, wallet_event):
            assert event["outcome"] == "rejected"
            assert event["details"] == {"checkout_id": checkout_id, "reason": reason}

        replay = client.post(f"{review_url}/reject", headers=trace_headers, json={"reason": "retry"})
        assert replay.status_code == 200, replay.json()
        assert replay.json() == rejected.json()
        assert audit_events(client, session["trace_id"]) == events

        approval = client.post(f"{review_url}/approve", headers=trace_headers, json={"credential_id": "credential-demo"})
        assert approval.status_code == 409, approval.json()
        assert approval.json()["code"] == "decision_conflict"
