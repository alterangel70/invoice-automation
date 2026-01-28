"""
Prometheus Metrics Adapter - Infrastructure implementation
"""
from typing import Dict, Optional
from prometheus_client import Counter, Histogram, Gauge

from ...domain.ports import IMetrics


# Singleton instances - initialized once
_counters = None
_histograms = None
_gauges = None


def _initialize_metrics():
    """Initialize Prometheus metrics once"""
    global _counters, _histograms, _gauges
    
    if _counters is not None:
        return
    
    # Counters - Monotonically increasing
    _counters = {
        "invoices_extracted_total": Counter(
            "invoices_extracted_total",
            "Total number of invoices extracted",
            ["status", "content_type"]
        ),
        "batch_extractions_total": Counter(
            "batch_extractions_total",
            "Total number of batch extractions",
            ["status"]
        )
    }
    
    # Histograms - Distribution of values
    _histograms = {
        "extraction_duration_seconds": Histogram(
            "extraction_duration_seconds",
            "Time taken to extract invoice text",
            ["content_type"],
            buckets=[0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0]
        ),
        "invoice_size_bytes": Histogram(
            "invoice_size_bytes",
            "Size of invoice files in bytes",
            ["content_type"],
            buckets=[1024, 10240, 102400, 1048576, 10485760]  # 1KB to 10MB
        )
    }
    
    # Gauges - Current value
    _gauges = {
        "active_extractions": Gauge(
            "active_extractions",
            "Number of extractions currently in progress"
        ),
        "last_extraction_timestamp": Gauge(
            "last_extraction_timestamp",
            "Timestamp of last successful extraction"
        )
    }


class PrometheusMetrics(IMetrics):
    """
    Prometheus implementation of IMetrics port
    """
    
    def __init__(self):
        """Initialize Prometheus metrics (singleton pattern)"""
        _initialize_metrics()
        self._counters = _counters
        self._histograms = _histograms
        self._gauges = _gauges
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None) -> None:
        """Increment a counter metric"""
        if name in self._counters:
            if labels:
                self._counters[name].labels(**labels).inc(value)
            else:
                self._counters[name].inc(value)
    
    def record_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a value in a histogram metric"""
        if name in self._histograms:
            if labels:
                self._histograms[name].labels(**labels).observe(value)
            else:
                self._histograms[name].observe(value)
    
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Set a gauge metric to a specific value"""
        if name in self._gauges:
            if labels:
                self._gauges[name].labels(**labels).set(value)
            else:
                self._gauges[name].set(value)


class NoOpMetrics(IMetrics):
    """
    No-op implementation for when metrics are disabled
    """
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None) -> None:
        pass
    
    def record_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        pass
    
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        pass
