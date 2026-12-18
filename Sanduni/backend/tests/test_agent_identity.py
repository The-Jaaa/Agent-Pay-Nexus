import base64
import hashlib
import hmac
import importlib.util
import json
import os
from pathlib import Path
from time import time

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app import agent_identity, agent_telemetry
from app.common import uid
from app.main import app
from test_end_to_end import test_full_purchase_flow_is_traced_end_to_end as verify_purchase


ISSUER = "https://identity.example.test"
CLIENT_ID = "test-registered-shopping-agent"
SECRET = "test-agentid-client-secret"
AUDIENCE = "agentpay-test"
KID = "test-signing-key"
SERVICE = {"X-AgentPay-Caller": "shopping-agent", "X-Service-Token": "test-shopping"}
WALLET = {"X-AgentPay-Caller": "secure-wallet", "X-Service-Token": "test-wallet"}


@pytest.fixture(scope="module")
def signing_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def identity(monkeypatch, signing_key):
    for name, value in {
        "AGENTID_MODE": "required",
        "AGENTID_ISSUER": ISSUER,
        "AGENTID_JWKS_URL": ISSUER + "/jwks",
        "AGENTID_CLIENT_ID": CLIENT_ID,
        "AGENTID_CLIENT_SECRET": SECRET,
        "AGENTID_AUDIENCE": "",
    }.items():
        monkeypatch.setenv(name, value)
    public = jwt.algorithms.RSAAlgorithm.to_jwk(signing_key.public_key(), as_dict=True)
    public.update(kid=KID, alg="RS256", use="sig")
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", lambda _self: {"keys": [public]})
    agent_identity._jwks_client.cache_clear()
    yield
    agent_identity._jwks_client.cache_clear()


def claims(**changes):
    now = int(time())
    return {"iss": ISSUER, "iat": now, "nbf": now, "exp": now + 300, "aud": AUDIENCE,
            "client_id": CLIENT_ID, "sub": "different-subject", **changes}


def signed(key, *, headers=None, **changes):
    return jwt.encode(claims(**changes), key, algorithm="RS256", headers=headers or {"kid": KID})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def submit(client, headers=None, *, component="shopping-agent", details=None):
    trace_id = uid("trace")
    response = client.post("/api/audit/events", headers={"X-Trace-Id": trace_id, **(headers or {})}, json={
        "trace_id": trace_id, "component": component,
        "event_type": "shopping.session.created" if component == "shopping-agent" else "checkout.approved",
        "outcome": "success", "details": details or {},
    })
    return response, trace_id


def assert_error(response, code):
    assert response.status_code == 403
    assert response.json()["code"] == code


def test_off_ignores_bearer_and_preserves_service_auth(monkeypatch, identity, signing_key):
    monkeypatch.setenv("AGENTID_MODE", "off")
    with TestClient(app) as client:
        assert submit(client, {**SERVICE, **bearer("fake")})[0].status_code == 202
        assert_error(submit(client, bearer(signed(signing_key)))[0], "forbidden_caller")


def test_optional_accepts_agentid_and_service_token(monkeypatch, identity, signing_key):
    monkeypatch.setenv("AGENTID_MODE", "optional")
    with TestClient(app) as client:
        assert submit(client, bearer(signed(signing_key)))[0].status_code == 202
        assert submit(client, SERVICE)[0].status_code == 202


def test_required_refuses_shopping_service_token_but_keeps_wallet(identity, signing_key):
    with TestClient(app) as client:
        assert submit(client, bearer(signed(signing_key)))[0].status_code == 202
        assert_error(submit(client, SERVICE)[0], "agent_identity_required")
        assert_error(submit(client)[0], "agent_identity_required")
        assert submit(client, WALLET, component="secure-wallet")[0].status_code == 202
        # The Wallet-only route still authenticates before looking up the session.
        response = client.post("/api/shopping/sessions/session_missing/mandates", headers=WALLET, json={})
        assert response.status_code != 403
        response = client.get("/api/audit/events", headers={
            "X-AgentPay-Caller": "audit", "X-Service-Token": "test-audit", **bearer("fake"),
        })
        assert response.status_code == 200


@pytest.mark.parametrize("failure", [
    "signature", "expired", "issuer", "client", "audience", "none", "hmac",
    "kid", "unavailable", "missing_exp", "missing_iat", "future_iat", "future_nbf",
])
def test_required_rejects_invalid_tokens(monkeypatch, identity, signing_key, failure):
    now = int(time())
    token = signed(signing_key)
    if failure == "signature":
        token = signed(rsa.generate_private_key(public_exponent=65537, key_size=2048))
    elif failure == "expired":
        token = signed(signing_key, exp=now - 60)
    elif failure == "issuer":
        token = signed(signing_key, iss="https://wrong.example.test")
    elif failure == "client":
        token = signed(signing_key, azp="wrong-client")
    elif failure == "audience":
        monkeypatch.setenv("AGENTID_AUDIENCE", "other-audience")
    elif failure == "none":
        token = jwt.encode(claims(), "", algorithm="none", headers={"kid": KID})
    elif failure == "hmac":
        def segment(value):
            return base64.urlsafe_b64encode(value).rstrip(b"=")
        header = segment(json.dumps({"alg": "HS256", "kid": KID}).encode())
        payload = segment(json.dumps(claims()).encode())
        message = header + b"." + payload
        public = signing_key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        token = (message + b"." + segment(hmac.new(public, message, hashlib.sha256).digest())).decode()
    elif failure == "kid":
        token = signed(signing_key, headers={"kid": "unknown-key"})
    elif failure == "unavailable":
        def unavailable(_self):
            raise jwt.PyJWKClientConnectionError("unavailable")
        monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", unavailable)
    elif failure in ("missing_exp", "missing_iat"):
        data = claims()
        data.pop(failure.removeprefix("missing_"))
        token = jwt.encode(data, signing_key, algorithm="RS256", headers={"kid": KID})
    elif failure == "future_iat":
        token = signed(signing_key, iat=now + 60)
    elif failure == "future_nbf":
        token = signed(signing_key, nbf=now + 60)
    with TestClient(app) as client:
        assert_error(submit(client, bearer(token))[0], "agent_identity_invalid")


@pytest.mark.parametrize("auth", ["Bearer fake", "Bearer", "Bearer " + "x" * 8193, "bearer a b"])
def test_optional_invalid_bearer_never_falls_through(monkeypatch, identity, auth):
    monkeypatch.setenv("AGENTID_MODE", "optional")
    with TestClient(app) as client:
        assert_error(submit(client, {**SERVICE, "Authorization": auth})[0], "forbidden_caller")


@pytest.mark.parametrize("missing", ["AGENTID_ISSUER", "AGENTID_JWKS_URL", "AGENTID_CLIENT_ID"])
def test_required_missing_configuration_fails_closed(monkeypatch, identity, signing_key, missing, caplog):
    monkeypatch.delenv(missing)
    with TestClient(app) as client:
        assert_error(submit(client, bearer(signed(signing_key)))[0], "agent_identity_invalid")
        assert_error(submit(client, SERVICE)[0], "agent_identity_required")
    assert caplog.text.count("AgentID configuration incomplete") == 1


def test_audience_and_client_claim_priority(monkeypatch, identity, signing_key):
    monkeypatch.setenv("AGENTID_AUDIENCE", AUDIENCE)
    with TestClient(app) as client:
        assert submit(client, bearer(signed(signing_key, aud=["other", AUDIENCE])))[0].status_code == 202
        assert submit(client, bearer(signed(signing_key, azp=CLIENT_ID, client_id="other")))[0].status_code == 202
        assert_error(submit(client, bearer(signed(signing_key, azp=None)))[0], "agent_identity_invalid")
        data = claims(sub=CLIENT_ID)
        data.pop("client_id")
        token = jwt.encode(data, signing_key, algorithm="RS256", headers={"kid": KID})
        assert submit(client, {"Authorization": f"bEaReR {token}"})[0].status_code == 202


def test_required_mode_preserves_full_purchase(identity):
    with TestClient(app) as client:
        verify_purchase((client, {"X-Admin-Token": os.environ["ADMIN_TOKEN"]}))


def test_agentid_metadata_excludes_credentials(monkeypatch, identity, signing_key, caplog):
    monkeypatch.setenv("AMP_OTEL_ENDPOINT", "http://observer.example.test/otel")
    monkeypatch.setenv("AMP_AGENT_API_KEY", "test-ingestion-key")
    exporter = InMemorySpanExporter()
    agent_telemetry.configure(exporter=exporter)
    token = signed(signing_key)
    invalid = signed(signing_key, client_id="wrong-client")
    try:
        with TestClient(app) as client, agent_telemetry.agent_span("test_auth", "session_test", "trace_test"):
            response, trace_id = submit(client, bearer(token), details={"note": f"{token} {CLIENT_ID} {SECRET}"})
            assert response.status_code == 202
            assert_error(submit(client, bearer(invalid))[0], "agent_identity_invalid")
            events = client.get("/api/audit/events", params={"trace_id": trace_id},
                                headers={"X-Admin-Token": os.environ["ADMIN_TOKEN"]}).json()
    finally:
        agent_telemetry.shutdown()
    assert events[0]["details"] == {"note": "[redacted] [redacted] [redacted]"}
    span, = exporter.get_finished_spans()
    assert span.attributes["agentpay.caller_auth"] == "agentid"
    recorded = repr((events, span.attributes, span.events, caplog.text))
    assert all(value not in recorded for value in (token, invalid, CLIENT_ID, SECRET))
    assert "agentid_wrong_client" in caplog.text


@pytest.mark.parametrize("mode,credentials,code,auth", [
    ("off", "service", 200, "service_token"),
    ("off", "valid", 403, "forbidden_caller"),
    ("optional", "service", 200, "service_token"),
    ("optional", "valid", 200, "agentid"),
    ("optional", "invalid_with_service", 403, "forbidden_caller"),
    ("required", "valid", 200, "agentid"),
    ("required", "service", 403, "agent_identity_required"),
    ("required", "missing", 403, "agent_identity_required"),
    ("required", "invalid_with_service", 403, "agent_identity_invalid"),
    ("required", "wallet", 403, "forbidden_caller"),
])
def test_identity_endpoint_response_and_audit(monkeypatch, identity, signing_key, mode, credentials, code, auth):
    monkeypatch.setenv("AGENTID_MODE", mode)
    headers = {
        "service": SERVICE, "valid": bearer(signed(signing_key)),
        "invalid_with_service": {**SERVICE, **bearer("fake")}, "wallet": WALLET, "missing": {},
    }[credentials]
    trace_id = uid("trace")
    with TestClient(app) as client:
        response = client.get("/api/shopping/agent-identity", headers={**headers, "X-Trace-Id": trace_id})
        events = client.get("/api/audit/events", params={"trace_id": trace_id},
                            headers={"X-Admin-Token": os.environ["ADMIN_TOKEN"]}).json()
    assert response.status_code == code
    if code == 200:
        assert response.json() == {"caller": "shopping-agent", "auth": auth, "mode": mode}
        event, = events
        assert (event["component"], event["event_type"], event["outcome"], event["details"]) == (
            "shopping-agent", "agent.identity.verified", "success", {"auth": auth},
        )
    else:
        assert response.json()["code"] == auth
        assert events == []


@pytest.mark.parametrize("success", [True, False])
def test_demo_prints_only_statuses(monkeypatch, capsys, success):
    path = Path(__file__).resolve().parents[2] / "scripts" / "agentid_demo.py"
    spec = importlib.util.spec_from_file_location("agentid_demo", path)
    demo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(demo)
    fake_token = "test-generated-access-token"
    basic = base64.b64encode((CLIENT_ID + ":" + SECRET).encode()).decode()
    monkeypatch.setattr(demo, "load_settings", lambda _file: {
        "AGENTID_CLIENT_ID": CLIENT_ID, "AGENTID_CLIENT_SECRET": SECRET,
        "AGENTID_TOKEN_URL": ISSUER + "/oauth2/token", "CONNECT_HOST": "127.0.0.1",
    })
    responses = iter([
        (403, {"code": "agent_identity_required"}), (403, {"code": "agent_identity_invalid"}),
        (200, {"access_token": fake_token}),
        (200, {"caller": "shopping-agent", "auth": "agentid", "mode": "required"}) if success
        else (401, {"detail": fake_token}),
    ])
    def request(url, method="GET", **kwargs):
        assert (method == "POST") == (url == ISSUER + "/oauth2/token")
        if method == "POST":
            assert kwargs["connect_host"] == "127.0.0.1"
            assert kwargs["headers"]["Authorization"] == "Basic " + basic
        return next(responses)
    monkeypatch.setattr(demo, "request", request)
    assert demo.main([]) == (0 if success else 1)
    output = capsys.readouterr().out
    assert all(value not in output for value in (fake_token, CLIENT_ID, SECRET, basic))
    assert output.splitlines() == [
        "No credentials: 403 agent_identity_required",
        "Forged token: 403 agent_identity_invalid",
        "Real token: 200 auth=agentid" if success else "Real token: 401 unexpected_response",
    ]
