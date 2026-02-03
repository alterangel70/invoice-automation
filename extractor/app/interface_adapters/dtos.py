"""
DTOs (Data Transfer Objects) for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class InvoiceUploadResponse(BaseModel):
    """Response for single invoice upload"""
    invoice_id: str
    filename: str
    content_hash: str  # SHA256 hash for duplicate detection
    extracted_text: Optional[str] = None
    extracted_markdown: Optional[str] = None
    processed_at: datetime
    metadata: Optional[dict] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "invoice_id": "123e4567-e89b-12d3-a456-426614174000",
                "filename": "invoice_001.pdf",
                "content_hash": "a1b2c3d4e5f6...",
                "extracted_text": "Invoice text...",
                "extracted_markdown": "# Invoice\n...",
                "processed_at": "2026-01-23T10:30:00",
                "metadata": {"content_type": "application/pdf"}
            }
        }


class BatchInvoiceUploadResponse(BaseModel):
    """Response for batch invoice upload"""
    total_processed: int
    results: List[InvoiceUploadResponse]
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_processed": 2,
                "results": [
                    {
                        "invoice_id": "123e4567-e89b-12d3-a456-426614174000",
                        "filename": "invoice_001.pdf",
                        "extracted_text": "Invoice 1 text...",
                        "extracted_markdown": "# Invoice 1\n...",
                        "processed_at": "2026-01-23T10:30:00"
                    }
                ]
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "UnsupportedFormatException",
                "detail": "Only PDF files are supported"
            }
        }
