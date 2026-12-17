import json
import os

import httpx
import pytest
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app import agent_telemetry
from app.main import app
from test_end_to_end import test_full_purchase_flow_is_traced_end_to_end as verify_purchase


AMP_KEY = "test-local-trace-credential"
GATEWAY_KEY = "test-local-gateway-credential"
SHOPPING_QUERY = "find headphones under $150"


@pytest.fixture
def telemetry_env(monkeypatch):
    monkeypatch.setenv("AMP_OTEL_ENDPOINT", "http://observer.example.test/otel")
    monkeypatch.setenv("AMP_AGENT_API_KEY", AMP_KEY)
    for name in ("AMP_AGENT_NAME", "AMP_AGENT_VERSION", "AGENTPAY_LLM_PROVIDER"):
        monkeypatch.delenv(name, raising=False)
    yield
    agent_telemetry.shutdown()


@pytest.mark.parametrize("missing", ["AMP_OTEL_ENDPOINT", "AMP_AGENT_API_KEY"])
def test_tracing_requires_both_settings(monkeypatch, telemetry_env, missing):
    monkeypatch.delenv(missing)
    exporter = InMemorySpanExporter()
    agent_telemetry.configure(exporter=exporter)

    with TestClient(app) as client, agent_telemetry.agent_span("create_session", "session_test", "trace_test"):
        verify_purchase((client, {"X-Admin-Token": os.environ["ADMIN_TOKEN"]}))

    assert not exporter.get_finished_spans()


def test_local_provider_keeps_the_global_provider_and_sets_resource_attributes(monkeypatch, telemetry_env):
    global_provider = trace.get_tracer_provider()
    monkeypatch.setenv("AMP_AGENT_VERSION", "v1")
    exporter = InMemorySpanExporter()
    agent_telemetry.configure(exporter=exporter)

    with agent_telemetry.agent_span("create_session", "session_test", "trace_test"):
        with agent_telemetry.tool_span("interpret_request"):
            pass

    assert trace.get_tracer_provider() is global_provider
    tool, agent = exporter.get_finished_spans()
    assert tool.parent.span_id == agent.context.span_id
    assert agent.resource.attributes["service.name"] == "agentpay-shopping-agent"
    assert agent.resource.attributes["agent-manager/agent-version"] == "v1"


@pytest.fixture
def exporter(telemetry_env):
    result = InMemorySpanExporter()
    agent_telemetry.configure(exporter=result)
    return result


def create_session(client):
    response = client.post("/api/shopping/sessions", json={"query": SHOPPING_QUERY, "budget": "150.00"})
    assert response.status_code == 201
    return response.json()


def test_session_and_interpretation_share_trace_and_conversation(exporter):
    with TestClient(app) as client:
        session = create_session(client)
    tool, agent = exporter.get_finished_spans()
    assert session["interpreted_by"] == "rules"
    assert agent.name == "invoke_agent agentpay-shopping-agent"
    assert agent.attributes["gen_ai.conversation.id"] == session["id"]
    assert agent.attributes["agentpay.trace_id"] == session["trace_id"]
    assert agent.attributes["agentpay.operation"] == "create_session"
    assert tool.name == "execute_tool interpret_request"
    assert tool.attributes["gen_ai.tool.status"] == "success"
    assert tool.parent.span_id == agent.context.span_id
    assert all(span.resource.attributes["service.name"] == "agentpay-shopping-agent" for span in (agent, tool))


def test_purchase_records_each_shopping_tool_including_wallet_mandates(exporter):
    with TestClient(app) as client:
        verify_purchase((client, {"X-Admin-Token": os.environ["ADMIN_TOKEN"]}))
    spans = exporter.get_finished_spans()
    agents = {span.context.span_id: span for span in spans if span.attributes["traceloop.span.kind"] == "agent"}
    tools = [span for span in spans if span.attributes["traceloop.span.kind"] == "tool"]
    assert [agent.attributes["agentpay.operation"] for agent in agents.values()] == [
        "create_session", "offers", "select_offer", "mandates",
    ]
    assert [tool.attributes["gen_ai.tool.name"] for tool in tools] == [
        "interpret_request", "search_catalogue", "create_checkout", "submit_mandates",
    ]
    assert all(tool.parent.span_id in agents for tool in tools)
    assert len({agent.attributes["gen_ai.conversation.id"] for agent in agents.values()}) == 1
    assert len({agent.attributes["agentpay.trace_id"] for agent in agents.values()}) == 1


@pytest.mark.parametrize("statuses", [(200,), (401,), (502, 200)])
def test_gemini_attempts_record_only_safe_metadata(monkeypatch, exporter, statuses):
    monkeypatch.setenv("AGENTPAY_LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_GATEWAY_URL", "https://gateway.example.test/gemini")
    monkeypatch.setenv("GEMINI_GATEWAY_API_KEY", GATEWAY_KEY)
    monkeypatch.setenv("GEMINI_GATEWAY_KEY_HEADER", "X-API-Key")
    monkeypatch.setenv("GEMINI_FALLBACK_MODEL", "gemini-retry")
    monkeypatch.setattr("app.shopping_gemini.RETRY_DELAY_SECONDS", 0)
    remaining = iter(statuses)

    async def post(_client, _url, **_kwargs):
        return httpx.Response(next(remaining), json={
            "candidates": [{"content": {"parts": [{"text": json.dumps({
                "keywords": ["headphones"], "max_price": 120, "quantity": 1,
            })}]}}],
            "modelVersion": "gemini-response",
            "usageMetadata": {"promptTokenCount": 27, "candidatesTokenCount": 8},
            "ignored": f"Bearer {AMP_KEY} {GATEWAY_KEY}",
        })

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    with TestClient(app) as client:
        session = create_session(client)

    spans = exporter.get_finished_spans()
    chats = [span for span in spans if span.attributes["traceloop.span.kind"] == "llm"]
    tool = next(span for span in spans if span.attributes["traceloop.span.kind"] == "tool")
    assert len(chats) == len(statuses)
    assert all(span.parent.span_id == tool.context.span_id for span in chats)
    assert chats[0].attributes["gen_ai.request.model"] == "gemini-3.5-flash-lite"

    for status, span in zip(statuses, chats, strict=True):
        attributes = span.attributes
        assert attributes["agentpay.llm_route"] == "gateway"
        assert attributes["gen_ai.operation.name"] == "chat"
        if status == 200:
            assert attributes["gen_ai.response.model"] == "gemini-response"
            assert type(attributes["gen_ai.usage.input_tokens"]) is int
            assert attributes["gen_ai.usage.input_tokens"] == 27
            assert type(attributes["gen_ai.usage.output_tokens"]) is int
            assert attributes["gen_ai.usage.output_tokens"] == 8
        else:
            assert span.status.status_code == trace.StatusCode.ERROR
            assert attributes["agentpay.fallback_reason"] == {
                401: "gemini_gateway_denied", 502: "gemini_server_error",
            }[status]
            assert attributes["gen_ai.usage.input_tokens"] == attributes["gen_ai.usage.output_tokens"] == 0
    if statuses == (401,):
        assert session["interpreted_by"] == "rules"
        assert session["fallback_reason"] == "gemini_gateway_denied"
    else:
        assert session["interpreted_by"] == "gemini"
    if len(chats) == 2:
        assert chats[1].attributes["gen_ai.request.model"] == "gemini-retry"
    for span in spans:
        recorded = repr((span.name, span.attributes, span.events, span.resource.attributes))
        assert all(value not in recorded for value in (SHOPPING_QUERY, GATEWAY_KEY, AMP_KEY, "Bearer"))


def test_exporter_exception_does_not_escape_the_request(telemetry_env, caplog):
    class BrokenExporter(InMemorySpanExporter):
        def export(self, spans):
            raise RuntimeError(f"Bearer {AMP_KEY}")

    agent_telemetry.configure(exporter=BrokenExporter())
    with TestClient(app) as client:
        assert create_session(client)["interpreted_by"] == "rules"
    assert "Shopping Agent trace export failed." in caplog.text
    assert AMP_KEY not in caplog.text
    assert "Bearer" not in caplog.text
