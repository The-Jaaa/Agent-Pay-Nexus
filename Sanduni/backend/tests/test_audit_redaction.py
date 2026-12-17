import pytest
from fastapi.testclient import TestClient

from app.common import uid
from app.main import app


def stored_details(details):
    trace_id = uid("trace")
    with TestClient(app) as client:
        posted = client.post(
            "/api/audit/events",
            headers={"X-Trace-Id": trace_id, "X-AgentPay-Caller": "audit", "X-Service-Token": "test-audit"},
            json={
                "trace_id": trace_id,
                "component": "audit",
                "event_type": "admin.prepare",
                "outcome": "success",
                "details": details,
            },
        )
        assert posted.status_code == 202
        response = client.get("/api/audit/events", params={"trace_id": trace_id}, headers={"X-Admin-Token": "test-admin"})
        assert response.status_code == 200
        event, = response.json()
        return event["details"]


def test_audit_redacts_provider_keys_and_the_admin_token(monkeypatch):
    gemini_key = "Example.Gemini+Key"
    gateway_key = f"{gemini_key}.Gateway"
    monkeypatch.setenv("GEMINI_API_KEY", gemini_key)
    monkeypatch.setenv("GEMINI_GATEWAY_API_KEY", gateway_key)
    monkeypatch.setenv("ADMIN_TOKEN", "test-admin")

    assert stored_details({
        "message": f"gemini={gemini_key}, gateway={gateway_key}",
        "api_key": "drop this",
        "nested": [gemini_key.lower(), {"note": gateway_key.upper(), "apiKey": "drop this"}],
        "x-api-key": "drop this",
        "admin": "TEST-ADMIN",
    }) == {
        "message": "gemini=[redacted], gateway=[redacted]",
        "nested": ["[redacted]", {"note": "[redacted]"}],
        "admin": "[redacted]",
    }


@pytest.mark.parametrize("configured", [None, "", "and"])
def test_missing_empty_and_short_settings_preserve_audit_text(monkeypatch, configured):
    monkeypatch.delenv("GEMINI_GATEWAY_API_KEY", raising=False)
    if configured is None:
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    else:
        monkeypatch.setenv("GEMINI_API_KEY", configured)

    details = {"note": "Merchant and wallet"}
    assert stored_details(details) == details
