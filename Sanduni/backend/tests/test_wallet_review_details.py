from fastapi.testclient import TestClient

from app.main import app
from app.security import digest, require_checkout_claims


ADMIN = {"X-Admin-Token": "test-admin"}


def test_wallet_review_shows_items_and_budget_with_original_checkout_evidence():
    with TestClient(app) as client:
        assert client.post("/api/admin/reset-all", headers=ADMIN).status_code == 200
        created = client.post("/api/shopping/sessions", json={"query": "headphones", "budget": "150.00"})
        assert created.status_code == 201, created.json()
        session = created.json()
        selected = client.post(
            f"/api/shopping/sessions/{session['id']}/select",
            headers={"X-Trace-Id": session["trace_id"]},
            json={"product_id": "product-sony", "quantity": 1},
        )
        assert selected.status_code == 200, selected.json()
        checkout = selected.json()
        claims = require_checkout_claims(checkout["checkout_jwt"])
        assert claims is not None

        response = client.get("/api/wallet/reviews")
        assert response.status_code == 200, response.json()
        review = next(row for row in response.json() if row["id"] == checkout["checkout_id"])
        assert review["items"] == [
            {"product_id": "product-sony", "name": "Sony WH-CH720N", "quantity": 1, "unit_price": "128.00"},
        ]
        assert review["budget"] == "150.00"
        assert review["checkout_hash"] == digest(claims.model_dump())
        assert review["total"] == claims.total == "128.00"
