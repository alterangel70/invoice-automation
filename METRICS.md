# Prometheus Metrics - Invoice Extractor

This document describes all metrics available at the `/metrics` endpoint of the extractor service.

## Metrics Access

- **Endpoint**: http://localhost:8020/metrics
- **Prometheus UI**: http://localhost:9090
- **Format**: Prometheus text format
- **Scrape interval**: 15 seconds

---

## Business Metrics (Custom)

### `invoices_extracted_total`
**Type**: Counter  
**Labels**: `status`, `content_type`  
**Description**: Total count of processed invoices, segmented by result and content type.

**Label values**:
- `status`: `success` | `error`
- `content_type`: `application/pdf`, `image/png`, etc.

**Use case**: Monitor invoice volume and success/error rate.

**Example**:
```promql
# Success rate in last 24h
rate(invoices_extracted_total{status="success"}[24h])

# Error percentage
sum(invoices_extracted_total{status="error"}) / sum(invoices_extracted_total) * 100
```

---

### `extraction_duration_seconds`
**Type**: Histogram  
**Labels**: `content_type`  
**Buckets**: 0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0 seconds  
**Description**: Distribution of time taken to extract text from an invoice.

**Use case**: Analyze performance and detect degradations.

**Example**:
```promql
# 95th percentile duration
histogram_quantile(0.95, rate(extraction_duration_seconds_bucket[5m]))

# Average duration
rate(extraction_duration_seconds_sum[5m]) / rate(extraction_duration_seconds_count[5m])
```

---

### `invoice_size_bytes`
**Type**: Histogram  
**Labels**: `content_type`  
**Buckets**: 1KB, 10KB, 100KB, 1MB, 10MB  
**Description**: Distribution of processed invoice file sizes.

**Use case**: Understand data volume processed and detect abnormally large files.

**Example**:
```promql
# Average invoice size
rate(invoice_size_bytes_sum[5m]) / rate(invoice_size_bytes_count[5m])

# Invoices larger than 1MB
invoice_size_bytes_bucket{le="1.048576e+06"}
```

---

### `batch_extractions_total`
**Type**: Counter  
**Labels**: `status`  
**Description**: Count of batch operations (multiple invoice extraction).

**Label values**:
- `status`: `success` | `error`

**Use case**: Monitor batch endpoint usage.

---

### `active_extractions`
**Type**: Gauge  
**Description**: Number of extractions currently in progress.

**Use case**: Detect service saturation.

**Example**:
```promql
# Alert if more than 5 concurrent extractions
active_extractions > 5
```

---

### `last_extraction_timestamp`
**Type**: Gauge  
**Description**: Unix timestamp of the last successful extraction.

**Use case**: Detect service inactivity.

**Example**:
```promql
# Alert if no activity in 1 hour
time() - last_extraction_timestamp > 3600
```

---

## HTTP Metrics (Auto-instrumented)

### `http_requests_total`
**Type**: Counter  
**Labels**: `handler`, `method`, `status`  
**Description**: Total HTTP requests received.

**Example**:
```promql
# Requests per second
rate(http_requests_total[1m])

# HTTP error rate
rate(http_requests_total{status=~"5xx"}[5m])
```

---

### `http_request_duration_seconds`
**Type**: Histogram  
**Labels**: `handler`, `method`  
**Buckets**: 0.1, 0.5, 1.0, +Inf  
**Description**: HTTP request latency by endpoint.

**Example**:
```promql
# P95 latency for extract endpoint
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{handler="/api/v1/extract"}[5m]))
```

---

### `http_request_size_bytes` / `http_response_size_bytes`
**Type**: Summary  
**Labels**: `handler`  
**Description**: Size of HTTP requests/responses.

---

## Python System Metrics

### `python_gc_*`
**Description**: Python Garbage Collector statistics (generations 0, 1, 2).

### `process_virtual_memory_bytes`
**Type**: Gauge  
**Description**: Virtual memory used by the process.

### `process_resident_memory_bytes`
**Type**: Gauge  
**Description**: Physical RAM used (RSS).

### `process_cpu_seconds_total`
**Type**: Counter  
**Description**: Total CPU time consumed.

### `process_open_fds`
**Type**: Gauge  
**Description**: Open file descriptors.

---

## Useful Queries

### SLI/SLO Monitoring

```promql
# Availability (uptime)
up{job="invoice-extractor"}

# P99 latency
histogram_quantile(0.99, rate(extraction_duration_seconds_bucket[5m]))

# Error rate
sum(rate(invoices_extracted_total{status="error"}[5m])) / sum(rate(invoices_extracted_total[5m])) * 100
```

### Capacity Planning

```promql
# Throughput (invoices/minute)
rate(invoices_extracted_total[5m]) * 60

# Memory usage
process_resident_memory_bytes / 1024 / 1024 / 1024  # in GB
```

### Suggested Alerts

```promql
# High error rate (>5%)
sum(rate(invoices_extracted_total{status="error"}[5m])) / sum(rate(invoices_extracted_total[5m])) > 0.05

# High latency (P95 > 30s)
histogram_quantile(0.95, rate(extraction_duration_seconds_bucket[5m])) > 30

# Service inactive (no extractions in 2h)
time() - last_extraction_timestamp > 7200
```

---

## Retention

- **Development**: 7 days
- **Production**: Adjust as needed (recommended 30 days)

## Notes

- HTTP metrics exclude Prometheus scraping (`/metrics`) to avoid log noise
- All durations are in seconds
- All sizes are in bytes
- Timestamps are Unix epoch (seconds since 1970-01-01)
