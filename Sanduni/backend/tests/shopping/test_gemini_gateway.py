import json
import ssl

import httpx
import pytest

from test_gemini_understanding import TEST_KEY, client, create_session, creation_event


GATEWAY_URL = "https://gateway.example.test/gemini"
GATEWAY_KEY = "test-wso2-gateway-key"
GATEWAY_HEADER = "x-gateway-key"
GATEWAY_SETTINGS = {
    "GEMINI_GATEWAY_URL": GATEWAY_URL + "/",
    "GEMINI_GATEWAY_API_KEY": GATEWAY_KEY,
    "GEMINI_GATEWAY_KEY_HEADER": GATEWAY_HEADER,
    "GEMINI_GATEWAY_CA_FILE": "",
}


@pytest.fixture(autouse=True)
def clear_gateway_settings(monkeypatch):
    for name in GATEWAY_SETTINGS:
        monkeypatch.delenv(name, raising=False)


def enable_gateway(monkeypatch, **overrides):
    monkeypatch.setenv("AGENTPAY_LLM_PROVIDER", "gemini")
    for name, value in (GATEWAY_SETTINGS | overrides).items():
        monkeypatch.setenv(name, value)


def mock_gateway(monkeypatch, status=200, keywords=("headphones",)):
    calls = []

    async def post(_client, url, **kwargs):
        calls.append((url, kwargs))
        text = json.dumps({"keywords": list(keywords), "max_price": 120, "quantity": 1})
        return httpx.Response(status, json={"candidates": [{"content": {"parts": [{"text": text}]}}]})

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    return calls


@pytest.mark.parametrize("with_direct_key", [False, True])
def test_gateway_uses_only_gateway_credentials(client, monkeypatch, with_direct_key):
    enable_gateway(monkeypatch)
    if with_direct_key:
        monkeypatch.setenv("GEMINI_API_KEY", TEST_KEY)
    calls = mock_gateway(monkeypatch)

    session = create_session(client)

    (url, request), = calls
    assert url == f"{GATEWAY_URL}/v1beta/models/gemini-3.5-flash-lite:generateContent"
    assert request["headers"] == {GATEWAY_HEADER: GATEWAY_KEY}
    assert TEST_KEY not in repr(calls)
    assert session["understood"]["max_price"] == "120.00"
    assert session["interpreted_by"] == "gemini"
    assert session["llm_route"] == "gateway"
    assert creation_event(client, session)["details"] == {
        "session_id": session["id"], "interpreted_by": "gemini", "llm_route": "gateway",
    }


@pytest.mark.parametrize(("name", "value"), [
    ("GEMINI_GATEWAY_URL", ""),
    ("GEMINI_GATEWAY_URL", "ftp://gateway.example.test"),
    ("GEMINI_GATEWAY_URL", "https://"),
    ("GEMINI_GATEWAY_URL", "https://gateway.example.test/gemini?query=1"),
    ("GEMINI_GATEWAY_URL", "https://generativelanguage.googleapis.com/gemini"),
    ("GEMINI_GATEWAY_API_KEY", ""),
    ("GEMINI_GATEWAY_KEY_HEADER", ""),
    ("GEMINI_GATEWAY_KEY_HEADER", "x-invalid header"),
])
def test_invalid_gateway_config_does_not_try_direct(client, monkeypatch, name, value):
    enable_gateway(monkeypatch, **{name: value})
    monkeypatch.setenv("GEMINI_API_KEY", TEST_KEY)
    session = create_session(client)
    assert session["llm_route"] == "gateway"
    assert session["interpreted_by"] == "rules"
    assert session["fallback_reason"] == "gemini_config_error"


def test_gateway_ca_keeps_certificate_and_hostname_verification(client, monkeypatch):
    enable_gateway(monkeypatch, GEMINI_GATEWAY_CA_FILE="gateway-ca.pem")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    default_context_calls = []

    def create_default_context(*, cafile):
        default_context_calls.append(cafile)
        return context

    monkeypatch.setattr("app.shopping_gemini.ssl.create_default_context", create_default_context)
    original_init = httpx.AsyncClient.__init__
    client_options = []

    def init(self, **kwargs):
        client_options.append(kwargs)
        original_init(self, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", init)
    mock_gateway(monkeypatch)
    assert create_session(client)["interpreted_by"] == "gemini"
    assert default_context_calls == ["gateway-ca.pem"]
    assert client_options == [{"verify": context}]
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname


@pytest.mark.parametrize(("status", "reason", "attempts"), [
    (401, "gemini_gateway_denied", 1),
    (403, "gemini_gateway_denied", 1),
    (429, "gemini_rate_limited", 2),
    (502, "gemini_server_error", 2),
    (501, "gemini_server_error", 1),
    (400, "gemini_http_error", 1),
])
def test_gateway_status_falls_back_to_rules(client, monkeypatch, status, reason, attempts):
    enable_gateway(monkeypatch)
    calls = mock_gateway(monkeypatch, status)
    monkeypatch.setattr("app.shopping_gemini.RETRY_DELAY_SECONDS", 0)
    monkeypatch.setenv("GEMINI_FALLBACK_MODEL", "gemini-fallback")

    session = create_session(client)
    assert len(calls) == attempts
    if attempts == 2:
        assert calls[1][0] == f"{GATEWAY_URL}/v1beta/models/gemini-fallback:generateContent"
    assert session["understood"] == {"keywords": ["headphones"], "max_price": "150.00", "quantity": 1}
    assert session["interpreted_by"] == "rules"
    assert session["fallback_reason"] == reason
    assert session["llm_route"] == "gateway"
    assert creation_event(client, session)["details"] == {
        "session_id": session["id"], "interpreted_by": "rules", "fallback_reason": reason, "llm_route": "gateway",
    }


@pytest.mark.parametrize("key", [GATEWAY_KEY, TEST_KEY])
def test_credentials_in_the_query_never_reach_transport_or_session(client, monkeypatch, caplog, key):
    enable_gateway(monkeypatch)
    monkeypatch.setenv("GEMINI_API_KEY", TEST_KEY)
    session = create_session(client, f"headphones {key}")
    assert session["fallback_reason"] == "gemini_invalid"
    assert session["query"] == "headphones"
    assert session["understood"]["keywords"] == ["headphones"]
    assert key not in json.dumps(session) + json.dumps(creation_event(client, session)) + caplog.text


@pytest.mark.parametrize("key", [GATEWAY_KEY, TEST_KEY])
def test_credentials_in_model_keywords_trigger_fallback(client, monkeypatch, caplog, key):
    enable_gateway(monkeypatch)
    monkeypatch.setenv("GEMINI_API_KEY", TEST_KEY)
    mock_gateway(monkeypatch, keywords=(key.upper(),))
    session = create_session(client)
    assert session["fallback_reason"] == "gemini_invalid"
    output = json.dumps(session) + json.dumps(creation_event(client, session)) + caplog.text
    assert key not in output.casefold()


def test_disabled_provider_omits_route_even_with_gateway_settings(client, monkeypatch):
    enable_gateway(monkeypatch)
    monkeypatch.delenv("AGENTPAY_LLM_PROVIDER")
    session = create_session(client)
    assert "llm_route" not in session
    assert "llm_route" not in creation_event(client, session)["details"]
