import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar

from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.sdk.trace.sampling import ALWAYS_ON
from opentelemetry.trace import StatusCode

from .observability import redact


DEFAULT_AGENT_NAME = "agentpay-shopping-agent"
logger = logging.getLogger(__name__)
_provider = None
_tracer = None
_agent_name = DEFAULT_AGENT_NAME
_exporting = ContextVar("agentpay_exporting_traces", default=False)
_otlp_logger = logging.getLogger(OTLPSpanExporter.__module__)


def _keep_external_otlp_logs(_record):
    # The exporter can log remote response details. Keep other exporters' logs untouched.
    return not _exporting.get()


class _SafeExporter(SpanExporter):
    def __init__(self, exporter):
        self._exporter = exporter

    def export(self, spans):
        token = _exporting.set(True)
        try:
            if self._exporter.export(spans) is SpanExportResult.SUCCESS:
                return SpanExportResult.SUCCESS
        except Exception:
            pass
        finally:
            _exporting.reset(token)
        logger.warning("Shopping Agent trace export failed.")
        return SpanExportResult.FAILURE

    def shutdown(self):
        try:
            self._exporter.shutdown()
        except Exception:
            logger.warning("Shopping Agent trace exporter did not shut down cleanly.")


def configure(*, exporter=None):
    """Start the local provider. An injected exporter uses synchronous processing for tests."""
    global _provider, _tracer, _agent_name
    endpoint = os.getenv("AMP_OTEL_ENDPOINT", "").strip().rstrip("/")
    key = os.getenv("AMP_AGENT_API_KEY", "").strip()
    if _provider is not None or not (endpoint and key):
        return
    provider = None
    try:
        agent_name = redact(os.getenv("AMP_AGENT_NAME", "").strip() or DEFAULT_AGENT_NAME)
        attributes = {"service.name": agent_name}
        if version := os.getenv("AMP_AGENT_VERSION", "").strip():
            attributes["agent-manager/agent-version"] = redact(version)
        provider = TracerProvider(resource=Resource(attributes), sampler=ALWAYS_ON, shutdown_on_exit=False)
        if exporter is None:
            otlp = OTLPSpanExporter(endpoint=f"{endpoint}/v1/traces", headers={"x-amp-api-key": key}, timeout=3)
            provider.add_span_processor(BatchSpanProcessor(_SafeExporter(otlp)))
        else:
            provider.add_span_processor(SimpleSpanProcessor(_SafeExporter(exporter)))
        tracer = provider.get_tracer(__name__)
    except Exception:
        if provider is not None:
            _close(provider)
        logger.warning("Shopping Agent tracing could not start.")
        return
    _otlp_logger.addFilter(_keep_external_otlp_logs)
    _agent_name, _provider, _tracer = agent_name, provider, tracer


def _close(provider):
    try:
        provider.shutdown()
    except Exception:
        logger.warning("Shopping Agent tracing did not shut down cleanly.")


def shutdown():
    global _provider, _tracer
    provider = _provider
    _tracer = _provider = None
    if provider is None:
        return
    try:
        try:
            if not provider.force_flush(timeout_millis=3000):
                logger.warning("Shopping Agent trace flush timed out.")
        except Exception:
            logger.warning("Shopping Agent trace flush failed.")
        _close(provider)
    finally:
        _otlp_logger.removeFilter(_keep_external_otlp_logs)


def _update(span, attributes, *, error=False):
    if span is None:
        return
    try:
        span.set_attributes(attributes)
        if error:
            span.set_status(StatusCode.ERROR)
    except Exception:
        logger.warning("Shopping Agent span could not be updated.")


def _safe_text(value):
    try:
        return redact(value)
    except Exception:
        logger.warning("Shopping Agent span metadata could not be redacted.")
        return "[redacted]"


@contextmanager
def _span(name, kind, operation, attributes, *, error_attributes=None):
    tracer = _tracer
    if tracer is None:
        yield None
        return
    try:
        scope = tracer.start_as_current_span(
            name,
            attributes={"traceloop.span.kind": kind, "gen_ai.operation.name": operation, **attributes},
            record_exception=False,
            set_status_on_exception=False,
        )
        span = scope.__enter__()
    except Exception:
        logger.warning("Shopping Agent span could not start.")
        yield None
        return
    try:
        yield span
    except BaseException:
        # Preserve application errors and cancellation without recording their details.
        _update(span, error_attributes or {}, error=True)
        raise
    finally:
        try:
            scope.__exit__(None, None, None)
        except Exception:
            logger.warning("Shopping Agent span could not end.")


@contextmanager
def agent_span(operation, session_id, trace_id):
    if _tracer is None:
        yield None
        return
    with _span(f"invoke_agent {_agent_name}", "agent", "invoke_agent", {
        "gen_ai.agent.name": _agent_name,
        "gen_ai.conversation.id": _safe_text(session_id),
        "agentpay.operation": operation,
        "agentpay.trace_id": _safe_text(trace_id),
    }) as span:
        yield span


@contextmanager
def llm_span(model, route):
    if _tracer is None:
        yield None
        return
    model = _safe_text(model)
    with _span(f"chat {model}", "llm", "chat", {
        "gen_ai.provider.name": "gcp.gemini",
        "gen_ai.system": "gemini",
        "gen_ai.request.model": model,
        "gen_ai.usage.input_tokens": 0,
        "gen_ai.usage.output_tokens": 0,
        "agentpay.llm_route": route,
    }) as span:
        yield span


def record_llm_usage(span, response_model, input_tokens, output_tokens):
    if span is None:
        return
    attributes = {
        "gen_ai.usage.input_tokens": input_tokens if type(input_tokens) is int and input_tokens >= 0 else 0,
        "gen_ai.usage.output_tokens": output_tokens if type(output_tokens) is int and output_tokens >= 0 else 0,
    }
    if response_model:
        attributes["gen_ai.response.model"] = _safe_text(response_model)
    _update(span, attributes)


def mark_llm_failure(span, reason):
    _update(span, {"agentpay.fallback_reason": reason}, error=True)


@contextmanager
def tool_span(tool_name):
    if _tracer is None:
        yield None
        return
    with _span(f"execute_tool {tool_name}", "tool", "execute_tool", {
        "gen_ai.tool.name": tool_name, "gen_ai.tool.status": "success",
    }, error_attributes={"gen_ai.tool.status": "error"}) as span:
        yield span
