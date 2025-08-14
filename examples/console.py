"""
Example usage of the otel_helper module.
"""
from otel_helper.helper import ExporterEnum, OpenTelemetryConfig, OpenTelemetryHelper


def example_usage():
    """Example of how to use the otel_helper module."""

    # Create configuration
    config = OpenTelemetryConfig(
        service_name="example-service", traces_sampler_ratio=1.0, metrics_interval=30000
    )

    # Set up console exporter
    config.traces.exporter = ExporterEnum.CONSOLE
    config.metrics.exporter = ExporterEnum.CONSOLE

    # Or set up OTLP exporter
    # config.traces.exporter = ExporterEnum.OTLP
    # config.metrics.exporter = ExporterEnum.OTLP
    # config.otlp_endpoint = "http://localhost:4317"

    # Initialize helper
    helper = OpenTelemetryHelper("example-service", config)

    # Create a trace and span
    with helper.start_span("example_operation") as span:
        span.set_attributes({"operation.type": "example", "user.id": "12345"})

        # Create a meter for metrics
        meter = helper.get_meter()
        # Create a counter
        counter1 = meter.create_counter(
            name="example.counter",
            unit="int",
            description="An example counter for demonstration purposes"
        )
        # Create a guage
        gauge1 = meter.create_gauge(
            name="example.guage",
            unit='int',
            description="An example guage for demonstration purposes" 
        )
        # Do some work
        print("Doing some work...")
        counter1.add(1, {"operation": "example"})
        gauge1.set(99, {"operation": "example"})

        # Nested span
        with helper.start_span("nested_operation") as nested_span:
            nested_span.set_attributes({"nested.value": "test"})
            print("Nested operation complete")

    print("Example complete")


if __name__ == "__main__":
    example_usage()
