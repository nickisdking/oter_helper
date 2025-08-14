"""
OpenTelemetry Helper implementation.
"""

import logging
from contextlib import contextmanager
from typing import Any, Dict, Optional

# Optional OpenTelemetry imports with fallbacks
try:
    from opentelemetry import trace, metrics
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
        OTLPMetricExporter,
    )
    
    from opentelemetry.exporter.richconsole import (
        RichConsoleSpanExporter,
        #RichConsoleMetricExporter,
    
    )
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.trace.sampling import TraceIdRatioBased
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader, ConsoleMetricExporter
    from opentelemetry.sdk.resources import Resource

    OPENTELEMETRY_AVAILABLE = True
except ImportError:
    OPENTELEMETRY_AVAILABLE = False
    # Create dummy classes for when OpenTelemetry is not available
    trace = None
    metrics = None

from otel_helper.config import ExporterEnum, OpenTelemetryConfig

logger = logging.getLogger(__name__)


class OpenTelemetryHelper:
    """
    Main OpenTelemetry helper class that provides simplified interfaces
    for tracing and metrics collection.
    """

    def __init__(self, service_name: str, config: OpenTelemetryConfig):
        """
        Initialize the OpenTelemetry helper.

        Args:
            service_name: Name of the service
            config: OpenTelemetry configuration
        """
        self.service_name = service_name
        self.config = config
        self._tracer = None
        self._meter = None
        self._initialized = False

        self._setup_telemetry()

    def _setup_telemetry(self):
        """Set up OpenTelemetry providers and exporters."""
        if not OPENTELEMETRY_AVAILABLE:
            logger.warning(
                "OpenTelemetry packages not available. Telemetry will be disabled."
            )
            self._initialized = True
            return

        try:
            # Create resource with service name
            resource = Resource.create({"service.name": self.service_name})

            # Setup tracing
            self._setup_tracing(resource)

            # Setup metrics
            self._setup_metrics(resource)

            self._initialized = True
            logger.info(f"OpenTelemetry initialized for service: {self.service_name}")

        except Exception as e:
            logger.error(f"Failed to initialize OpenTelemetry: {e}")
            raise

    def _setup_tracing(self, resource):
        """Setup OpenTelemetry tracing."""
        if not OPENTELEMETRY_AVAILABLE:
            return

        # Configure sampling
        sampler = None
        if self.config.traces_sampler_ratio is not None:
            sampler = TraceIdRatioBased(self.config.traces_sampler_ratio)

        # Create tracer provider
        tracer_provider = TracerProvider(resource=resource, sampler=sampler)

        # Configure exporter
        if self.config.traces.exporter == ExporterEnum.CONSOLE:
            exporter = RichConsoleSpanExporter()
        elif self.config.traces.exporter == ExporterEnum.OTLP:
            endpoint = self.config.otlp_endpoint or self.config.traces.endpoint
            if endpoint:
                exporter = OTLPSpanExporter(endpoint=endpoint)
            else:
                exporter = OTLPSpanExporter()  # Use default endpoint
        else:
            raise ValueError(
                f"Unsupported trace exporter: {self.config.traces.exporter}"
            )

        # Add span processor
        span_processor = BatchSpanProcessor(exporter)
        tracer_provider.add_span_processor(span_processor)

        # Set global tracer provider
        trace.set_tracer_provider(tracer_provider)
        self._tracer = trace.get_tracer(__name__)

    def _setup_metrics(self, resource):
        """Setup OpenTelemetry metrics."""
        if not OPENTELEMETRY_AVAILABLE:
            return

        # Configure exporter
        if self.config.metrics.exporter == ExporterEnum.CONSOLE:
            exporter = ConsoleMetricExporter()
        elif self.config.metrics.exporter == ExporterEnum.OTLP:
            endpoint = self.config.otlp_endpoint or self.config.metrics.endpoint
            if endpoint:
                exporter = OTLPMetricExporter(endpoint=endpoint)
            else:
                exporter = OTLPMetricExporter()  # Use default endpoint
        else:
            raise ValueError(
                f"Unsupported metrics exporter: {self.config.metrics.exporter}"
            )

        # Configure export interval
        export_interval_millis = (
            self.config.metrics_interval or 60000
        )  # Default to 60 seconds

        # Create metric reader
        metric_reader = PeriodicExportingMetricReader(
            exporter=exporter, export_interval_millis=export_interval_millis
        )

        # Create meter provider
        meter_provider = MeterProvider(
            resource=resource, metric_readers=[metric_reader]
        )

        # Set global meter provider
        metrics.set_meter_provider(meter_provider)
        self._meter = metrics.get_meter(__name__)

    @contextmanager
    def start_span(self, span_name: str, attributes: Optional[Dict[str, Any]] = None):
        """
        Start a new span with the given name.

        Args:
            span_name: Name of the span
            attributes: Optional attributes to set on the span

        Yields:
            The active span object
        """
        if not self._initialized or not self._tracer:
            # Fallback for when telemetry is not properly initialized
            yield _NoOpSpan()
            return

        with self._tracer.start_as_current_span(span_name) as span:
            if attributes:
                span.set_attributes(attributes)
            yield span

    def get_tracer(self):
        """Get the tracer instance."""
        return self._tracer

    def get_meter(self):
        """Get the meter instance."""
        return self._meter


class _NoOpSpan:
    """
    No-operation span for fallback when telemetry is not available.
    """

    def set_attributes(self, attributes: Dict[str, Any]):
        """No-op set_attributes method."""
        pass

    def set_attribute(self, key: str, value: Any):
        """No-op set_attribute method."""
        pass

    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """No-op add_event method."""
        pass

    def set_status(self, status):
        """No-op set_status method."""
        pass
