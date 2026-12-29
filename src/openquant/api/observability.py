"""Prometheus metrics + OpenTelemetry tracing for the FastAPI app."""

from __future__ import annotations

import os

from prometheus_client import Counter, Gauge, Histogram
from prometheus_fastapi_instrumentator import Instrumentator, metrics

# --- Custom domain metrics ---

backtest_runs_total = Counter(
    "openquant_backtest_runs_total",
    "Total backtest runs",
    ["strategy", "status"],
)

assistant_queries_total = Counter(
    "openquant_assistant_queries_total",
    "Total assistant queries",
    ["status"],
)

assistant_tool_calls_total = Counter(
    "openquant_assistant_tool_calls_total",
    "Total assistant tool calls",
    ["tool"],
)

model_inference_duration_seconds = Histogram(
    "openquant_model_inference_duration_seconds",
    "Model inference latency",
    ["model", "version"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

data_freshness_seconds = Gauge(
    "openquant_data_freshness_seconds",
    "Seconds since the latest Gold row was written",
    ["table"],
)


def setup_metrics(app) -> Instrumentator:
    """Attach prometheus-fastapi-instrumentator to the app.

    Exposes /metrics with:
      - http_requests_total{handler,status,method}
      - http_request_duration_seconds{handler,method}
      - http_request_size_bytes / http_response_size_bytes
      - inprogress requests gauge
    """
    instrumentator = Instrumentator(
        should_group_status_codes=False,
        should_ignore_untemplated=True,
        should_respect_env_var=False,
        should_instrument_requests_inprogress=True,
        excluded_handlers=["/metrics", "/health", "/ready"],
        inprogress_name="openquant_inprogress",
        inprogress_labels=True,
    )
    instrumentator.add(
        metrics.request_size(
            should_include_handler=True,
            should_include_method=False,
            should_include_status=True,
            metric_namespace="openquant",
            metric_subsystem="api",
        )
    ).add(
        metrics.response_size(
            should_include_handler=True,
            should_include_method=False,
            should_include_status=True,
            metric_namespace="openquant",
            metric_subsystem="api",
        )
    ).add(
        metrics.requests(
            should_include_handler=True,
            should_include_method=True,
            should_include_status=True,
            metric_namespace="openquant",
            metric_subsystem="api",
        )
    ).add(
        metrics.latency(
            should_include_handler=True,
            should_include_method=False,
            should_include_status=True,
            metric_namespace="openquant",
            metric_subsystem="api",
        )
    )
    instrumentator.instrument(app).expose(app, include_in_schema=False)
    return instrumentator


def setup_tracing(app) -> None:
    """Configure OpenTelemetry tracing → OTLP collector (optional)."""
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "")
    if not endpoint:
        return  # tracing disabled if no endpoint configured

    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    resource = Resource.create(
        {
            "service.name": os.environ.get("OTEL_SERVICE_NAME", "openquant-api"),
            "service.version": "1.0.0",
            "deployment.environment": os.environ.get("OPENQUANT_ENV", "dev"),
        }
    )
    provider = TracerProvider(resource=resource)
    provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=f"{endpoint}/v1/traces"))
    )
    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(app)
    HTTPXClientInstrumentor().instrument()
    # SQLAlchemy instrumentation (engine-agnostic — instruments all engines)
    SQLAlchemyInstrumentor().instrument()
