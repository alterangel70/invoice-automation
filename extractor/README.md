# Invoice Extractor Service

FastAPI service for extracting text from invoice documents using Docling with OCR support.

## Architecture

Built with **Clean Architecture** (4 layers):

```
app/
├── domain/                    # Business entities and interfaces
│   ├── entities.py            # Invoice, ExtractionResult
│   ├── ports.py               # IDocumentExtractor, ILogger, IMetrics
│   └── exceptions.py          # Domain exceptions
│
├── application/               # Use cases (business logic)
│   └── use_cases.py           # Extract single/batch invoices
│
├── infrastructure/            # External implementations
│   ├── docling_adapter.py     # Docling OCR integration
│   ├── seq_logger.py          # SEQ structured logging
│   ├── observability/
│   │   └── prometheus_adapter.py  # Prometheus metrics
│   └── web/
│       └── app.py             # FastAPI factory
│
├── interface_adapters/        # HTTP layer
│   ├── controllers.py         # API endpoints
│   └── dtos.py                # Request/Response models
│
└── main.py                    # Entry point
```

## Tech Stack

- **Framework**: FastAPI 0.115.6 + Uvicorn
- **Extraction**: Docling 2.70.0 (with Tesseract OCR)
- **Logging**: SEQ 2023.4 (structured logs)
- **Metrics**: Prometheus 2.48.0
- **Container**: Docker + Docker Compose

## API Endpoints

### `POST /api/v1/extract`
Extract text from a single invoice PDF.

**Request**: `multipart/form-data` with `file` field  
**Response**: JSON with extracted text, markdown, and metadata

### `POST /api/v1/extract-batch`
Extract text from multiple invoices in parallel.

**Request**: `multipart/form-data` with multiple `files`  
**Response**: JSON array of extraction results

### `GET /health`
Health check endpoint.

### `GET /metrics`
Prometheus metrics endpoint (scraped every 15s).

### `GET /docs`
Interactive API documentation (Swagger UI).

## Quick Start

```bash
# Start all services
docker-compose -f docker-compose.local.yml up -d --build

# Check service health
curl http://localhost:8020/health

# Extract invoice
curl -X POST http://localhost:8020/api/v1/extract \
  -F "file=@invoice.pdf"
```

## Service URLs

- **API**: http://localhost:8020
- **Swagger UI**: http://localhost:8020/docs
- **SEQ Logs**: http://localhost:5341
- **Prometheus**: http://localhost:9090
- **n8n**: http://localhost:5678
- **Ollama**: http://localhost:11434

## Observability

### Structured Logging (SEQ)
All requests, extractions, and errors are logged to SEQ with structured fields:
- Request ID, method, path, duration
- Invoice ID, filename, extraction duration
- Error context and stack traces

HTTP metrics scraping is excluded from logs to reduce noise.

### Metrics (Prometheus)
See [METRICS.md](../METRICS.md) for full documentation.

**Business metrics**:
- `invoices_extracted_total{status, content_type}` - Total invoices processed
- `extraction_duration_seconds{content_type}` - Extraction latency histogram
- `invoice_size_bytes{content_type}` - File size distribution
- `active_extractions` - Concurrent extractions gauge
- `last_extraction_timestamp` - Last successful extraction

**Auto-instrumented**:
- HTTP request metrics (count, duration, size)
- Python process metrics (memory, CPU, GC)

## Development

### Requirements
- Docker & Docker Compose
- Python 3.11+
- Tesseract OCR (in container)

### Project Structure
```
invoice-automation/
├── extractor/              # This service
├── n8n/                    # Workflow automation
├── ollama/                 # LLM service
├── docker-compose.local.yml
└── METRICS.md              # Metrics documentation
```

## Notes

- OCR is enabled by default for better text extraction
- Metrics singleton prevents duplicate registration errors
- SEQ version pinned to 2023.4 for stability
- Prometheus retention: 7 days (configurable)
```

### Locally
```bash
cd extractor
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8020 --reload
```

## Testing

API documentation available at:
- Swagger UI: http://localhost:8020/docs
- ReDoc: http://localhost:8020/redoc

## Features

- ✅ Clean Architecture with clear separation of concerns
- ✅ Single and batch invoice processing
- ✅ OCR support for scanned documents
- ✅ Markdown and plain text extraction
- ✅ Comprehensive error handling
- ✅ Dependency injection
- ✅ Type hints and Pydantic models
