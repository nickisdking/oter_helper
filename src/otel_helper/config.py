"""
Configuration classes and enums for OpenTelemetry setup.
"""


from enum import Enum
from typing import Optional
from pydantic import BaseModel, AnyHttpUrl
from pydantic import Field, field_validator


class ExporterEnum(Enum):
    """Enumeration of supported telemetry exporters."""

    CONSOLE = "console"
    OTLP = "otlp"


class TracesConfig(BaseModel):
    """Configuration for OpenTelemetry traces."""

    exporter: ExporterEnum = ExporterEnum.CONSOLE
    endpoint: Optional[AnyHttpUrl] = None


class MetricsConfig(BaseModel):
    """Configuration for OpenTelemetry metrics."""

    exporter: ExporterEnum = ExporterEnum.CONSOLE
    endpoint: Optional[AnyHttpUrl] = None


class OpenTelemetryConfig(BaseModel):
    """
    Complete OpenTelemetry configuration.

    Args:
        service_name: Name of the service for telemetry identification
        traces: Trace-specific configuration
        metrics: Metrics-specific configuration
        traces_sampler_ratio: Ratio of traces to sample (0.0 to 1.0)
        metrics_interval: Interval in milliseconds for metrics collection
        otlp_endpoint: OTLP endpoint URL override
    """

    service_name: str
    traces: TracesConfig = Field(default_factory=TracesConfig)
    metrics: MetricsConfig = Field(default_factory=MetricsConfig)
    traces_sampler_ratio: Optional[float] = None
    metrics_interval: Optional[int] = None
    otlp_endpoint: Optional[AnyHttpUrl] = None

    @field_validator("traces_sampler_ratio")
    def ratio_must_be_within_range(cls, v):
        if v is not None:
            if not (0.0 <= v <= 1.0):
                raise ValueError("traces_sampler_ratio must be between 0.0 and 1.0")

    @field_validator("metrics_interval")
    def interval_must_be_positive(cls, v):
        if v is not None:
            if v <= 0:
                raise ValueError("metrics_interval must be positive")
