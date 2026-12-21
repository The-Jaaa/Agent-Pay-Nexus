"""Best-effort Shopping Agent traces with redacted metadata and isolated SDK failures."""

import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar

from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.sdk.trace.sampling import ALWAYS_ON
from opentelemetry.trace import StatusCode
from requests.exceptions import RequestException

from .observability import redact

DEFAULT_AGENT_NAME = "agentpay-shopping-agent"
EXPORT_TIMEOUT_SECONDS = 3
FLUSH_TIMEOUT_MILLIS = 3000
UNKNOWN_TOKEN_COUNT = 0
logger = logging.getLogger(__name__)
_provider = None
_tracer = None
_agent_name = DEFAULT_AGENT_NAME
_exporting = ContextVar("agentpay_exporting_traces", default=False)
_otlp_logger = logging.getLogger(OTLPSpanExporter.__module__)


def _keep_external_otlp_logs(_record):
    # The exporter can log remote response details. Keep other exporters' logs untouched.
    return not _exporting.get()


@contextmanager
def _isolate_sdk_failure(message: str):
    try:
        yield
    except (RequestException, OSError, RuntimeError, TypeError, ValueError, RecursionError):
        logger.warning(message)
    except Exception:
        # SDK and exporter callbacks can raise arbitrary errors. Keep them out of the purchase path.
        logger.warning(message)


class _SafeExporter(SpanExporter):
    def __init__(self, exporter):
        self._exporter = exporter

    def export(self, spans):
        token = _exporting.set(True)
        try:
            with _isolate_sdk_failure("Shopping Agent trace export failed."):
                if self._exporter.export(spans) is SpanExportResult.SUCCESS:
                    return SpanExportResult.SUCCESS
                logger.warning("Shopping Agent trace export failed.")
        finally:
            _exporting.reset(token)
        return SpanExportResult.FAILURE

    def shutdown(self):
        with _isolate_sdk_failure("Shopping Agent trace exporter did not shut down cleanly."):
            self._exporter.shutdown()


def configure(*, exporter=None) -> None:
    """Start the local trace provider when configured, isolating setup failures.

    An injected exporter uses synchronous processing for tests.
    """
    global _provider, _tracer, _agent_name
    endpoint = os.getenv("AMP_OTEL_ENDPOINT", "").strip().rstrip("/")
    key = os.getenv("AMP_AGENT_API_KEY", "").strip()
    if _provider is not None or not (endpoint and key):
        return
    provider = None
    with _isolate_sdk_failure("Shopping Agent tracing could not start."):
        agent_name = redact(os.getenv("AMP_AGENT_NAME", "").strip() or DEFAULT_AGENT_NAME)
        attributes = {"service.name": agent_name}
        if version := os.getenv("AMP_AGENT_VERSION", "").strip():
            attributes["agent-manager/agent-version"] = redact(version)
        provider = TracerProvider(resource=Resource(attributes), sampler=ALWAYS_ON, shutdown_on_exit=False)
        if exporter is None:
            otlp = OTLPSpanExporter(
                endpoint=f"{endpoint}/v1/traces",
                headers={"x-amp-api-key": key},
                timeout=EXPORT_TIMEOUT_SECONDS,
            )
            provider.add_span_processor(BatchSpanProcessor(_SafeExporter(otlp)))
        else:
            provider.add_span_processor(SimpleSpanProcessor(_SafeExporter(exporter)))
        tracer = provider.get_tracer(__name__)
        _otlp_logger.addFilter(_keep_external_otlp_logs)
        _agent_name, _provider, _tracer = agent_name, provider, tracer
        return
    if provider is not None:
        _close(provider)


def _close(provider):
    with _isolate_sdk_failure("Shopping Agent tracing did not shut down cleanly."):
        provider.shutdown()


def shutdown() -> None:
    """Detach the provider and flush pending traces without propagating SDK failures."""
    global _provider, _tracer
    provider = _provider
    _tracer = _provider = None
    if provider is None:
        return
    try:
        with _isolate_sdk_failure("Shopping Agent trace flush failed."):
            if not provider.force_flush(timeout_millis=FLUSH_TIMEOUT_MILLIS):
                logger.warning("Shopping Agent trace flush timed out.")
        _close(provider)
    finally:
        _otlp_logger.removeFilter(_keep_external_otlp_logs)


def _update(span, attributes, *, error=False):
    if span is None:
        return
    with _isolate_sdk_failure("Shopping Agent span could not be updated."):
        span.set_attributes(attributes)
        if error:
            span.set_status(StatusCode.ERROR)


def _safe_text(value):
    with _isolate_sdk_failure("Shopping Agent span metadata could not be redacted."):
        return redact(value)
    return "[redacted]"


@contextmanager
def _span(name, kind, operation, attributes, *, error_attributes=None):
    tracer = _tracer
    if tracer is None:
        yield None
        return
    started = False
    with _isolate_sdk_failure("Shopping Agent span could not start."):
        scope = tracer.start_as_current_span(
            name,
            attributes={"traceloop.span.kind": kind, "gen_ai.operation.name": operation, **attributes},
            record_exception=False,
            set_status_on_exception=False,
        )
        span = scope.__enter__()
        started = True
    if not started:
        yield None
        return
    try:
        yield span
    except BaseException:
        # Preserve application errors and cancellation without recording their details.
        _update(span, error_attributes or {}, error=True)
        raise
    finally:
        with _isolate_sdk_failure("Shopping Agent span could not end."):
            scope.__exit__(None, None, None)


@contextmanager
def agent_span(operation: str, session_id: str, trace_id: str):
    """Yield an agent span with redacted workflow identifiers, or None when unavailable."""
    if _tracer is None:
        yield None
        return
    with _span(
        f"invoke_agent {_agent_name}",
        "agent",
        "invoke_agent",
        {
            "gen_ai.agent.name": _agent_name,
            "gen_ai.conversation.id": _safe_text(session_id),
            "agentpay.operation": operation,
            "agentpay.trace_id": _safe_text(trace_id),
        },
    ) as span:
        yield span


@contextmanager
def llm_span(model: str, route: str):
    """Yield a Gemini span for the model and route without request or response content."""
    if _tracer is None:
        yield None
        return
    model = _safe_text(model)
    with _span(
        f"chat {model}",
        "llm",
        "chat",
        {
            "gen_ai.provider.name": "gcp.gemini",
            "gen_ai.system": "gemini",
            "gen_ai.request.model": model,
            "gen_ai.usage.input_tokens": UNKNOWN_TOKEN_COUNT,
            "gen_ai.usage.output_tokens": UNKNOWN_TOKEN_COUNT,
            "agentpay.llm_route": route,
        },
    ) as span:
        yield span


def record_llm_usage(span, response_model, input_tokens, output_tokens) -> None:
    """Set validated token counts and a redacted response model on the span."""
    if span is None:
        return
    attributes = {
        "gen_ai.usage.input_tokens": input_tokens
        if type(input_tokens) is int and input_tokens >= 0
        else UNKNOWN_TOKEN_COUNT,
        "gen_ai.usage.output_tokens": output_tokens
        if type(output_tokens) is int and output_tokens >= 0
        else UNKNOWN_TOKEN_COUNT,
    }
    if response_model:
        attributes["gen_ai.response.model"] = _safe_text(response_model)
    _update(span, attributes)


def mark_llm_failure(span, reason: str) -> None:
    """Mark the LLM span failed using its public fallback reason code."""
    _update(span, {"agentpay.fallback_reason": reason}, error=True)


@contextmanager
def tool_span(tool_name: str):
    """Yield a child tool span without capturing inputs or exception details."""
    if _tracer is None:
        yield None
        return
    with _span(
        f"execute_tool {tool_name}",
        "tool",
        "execute_tool",
        {
            "gen_ai.tool.name": tool_name,
            "gen_ai.tool.status": "success",
        },
        error_attributes={"gen_ai.tool.status": "error"},
    ) as span:
        yield span
