import os

import pytest
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app import agent_telemetry
from app.main import app
from test_end_to_end import test_full_purchase_flow_is_traced_end_to_end as verify_purchase


AMP_KEY = "test-local-trace-credential"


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
