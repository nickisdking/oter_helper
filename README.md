# OpenTelemetry Helper

A simplified wrapper around OpenTelemetry that provides standardized telemetry configuration and easy-to-use interfaces for distributed tracing and metrics.

## Features

- **Simplified Configuration**: Easy setup of OpenTelemetry with sensible defaults
- **Multiple Exporters**: Support for console and OTLP exporters
- **Context Management**: Easy span creation with context managers
- **Graceful Fallback**: No-op behavior when telemetry is not available
- **Type Safety**: Full type hints for better development experience

## Installation

```bash
uv ......
```

## Quick Start

```python
from otel_helper import ExporterEnum, OpenTelemetryConfig, OpenTelemetryHelper

# Create configuration
config = OpenTelemetryConfig(
    service_name="my-service",
    traces_sampler_ratio=1.0,
    metrics_interval=30000
)

# Set exporter type
config.traces.exporter = ExporterEnum.CONSOLE
config.metrics.exporter = ExporterEnum.CONSOLE

# Initialize helper
helper = OpenTelemetryHelper("my-service", config)

# Use spans for tracing
with helper.start_span("my_operation") as span:
    span.set_attributes({
        "operation.type": "database",
        "user.id": "12345"
    })
    
    # Your code here
    print("Doing some work...")
```

## Configuration Options

### ExporterEnum

- `ExporterEnum.CONSOLE`: Export telemetry data to console
- `ExporterEnum.OTLP`: Export telemetry data to OTLP endpoint

### OpenTelemetryConfig

- `service_name`: Name of the service for telemetry identification
- `traces_sampler_ratio`: Ratio of traces to sample (0.0 to 1.0)
- `metrics_interval`: Interval in milliseconds for metrics collection
- `otlp_endpoint`: OTLP endpoint URL override

## OTLP Configuration

For OTLP export:

```python
config = OpenTelemetryConfig(
    service_name="my-service",
    otlp_endpoint="http://localhost:4317"
)
config.traces.exporter = ExporterEnum.OTLP
config.metrics.exporter = ExporterEnum.OTLP
```

## Integration with CLI Applications

The helper is designed to work well with CLI applications:

```python
import click
from otel_helper import ExporterEnum, OpenTelemetryConfig, OpenTelemetryHelper

@click.command()
@click.option("--otlp-service-name", default="my-service")
@click.option("--otlp-exporter", type=click.Choice(["console", "otlp"]), default="console")
@click.option("--otlp-traces-sampler-ratio", type=float, default=1.0)
@click.option("--otlp-endpoint", default=None)
def main(otlp_service_name, otlp_exporter, otlp_traces_sampler_ratio, otlp_endpoint):
    config = OpenTelemetryConfig(
        service_name=otlp_service_name,
        traces_sampler_ratio=otlp_traces_sampler_ratio,
        otlp_endpoint=otlp_endpoint
    )
    config.traces.exporter = ExporterEnum(otlp_exporter)
    config.metrics.exporter = ExporterEnum(otlp_exporter)
    
    helper = OpenTelemetryHelper(otlp_service_name, config)
    
    # Your application code here
```

## Testing

In tests, you can mock the helper:

```python
import pytest
from unittest import mock

@pytest.fixture(autouse=True)
def mock_otel_helper():
    with mock.patch("your_module.get_otel_helper") as mock_helper:
        yield mock_helper
```

## License

MIT License
