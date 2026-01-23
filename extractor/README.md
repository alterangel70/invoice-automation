# Invoice Extractor Service

API service for extracting text from invoice documents using Docling library.

## Architecture

This project follows **Clean Architecture** principles with the following layers:

```
app/
├── domain/              # Business entities and rules
│   ├── entities.py      # Invoice, ExtractionResult entities
│   ├── ports.py         # IDocumentExtractor interface
│   └── exceptions.py    # Domain exceptions
│
├── application/         # Use cases (business logic)
│   └── use_cases.py     # ExtractInvoiceTextUseCase, ExtractBatchInvoicesUseCase
│
├── infrastructure/      # External adapters and implementations
│   └── docling_adapter.py  # Docling implementation of IDocumentExtractor
│
├── interface_adapters/  # Controllers and DTOs
│   ├── controllers.py   # FastAPI routes
│   └── dtos.py         # Request/Response models
│
└── main.py             # Application entry point
```

## API Endpoints

### Single Invoice Extraction
```
POST /api/v1/extract
```
Upload a single PDF invoice and extract its text content.

**Request:**
- `file`: PDF file (multipart/form-data)

**Response:**
```json
{
  "invoice_id": "uuid",
  "filename": "invoice_001.pdf",
  "extracted_text": "Plain text content...",
  "extracted_markdown": "# Markdown content...",
  "processed_at": "2026-01-23T10:30:00",
  "metadata": {
    "content_type": "application/pdf",
    "ocr_enabled": true
  }
}
```

### Batch Invoice Extraction
```
POST /api/v1/extract-batch
```
Upload multiple PDF invoices and extract their text content.

**Request:**
- `files`: Array of PDF files (multipart/form-data)

**Response:**
```json
{
  "total_processed": 2,
  "results": [
    {
      "invoice_id": "uuid",
      "filename": "invoice_001.pdf",
      "extracted_text": "...",
      "extracted_markdown": "...",
      "processed_at": "2026-01-23T10:30:00"
    }
  ]
}
```

## Running the Service

### With Docker Compose
```bash
docker-compose -f docker-compose.local.yml up extractor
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
