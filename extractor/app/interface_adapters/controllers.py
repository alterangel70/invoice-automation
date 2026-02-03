"""
FastAPI controllers/routers for invoice extraction
"""
import hashlib
import os
from typing import List
from uuid import uuid5, NAMESPACE_OID, UUID
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from ..config import config
from ..domain.entities import Invoice
from ..domain.exceptions import (
    InvalidInvoiceException,
    ExtractionException,
    UnsupportedFormatException,
    ExtractorBusyException
)
from ..application.use_cases import (
    ExtractInvoiceTextUseCase,
    ExtractBatchInvoicesUseCase
)
from ..domain.ports import IInvoiceRepository
from .dtos import InvoiceUploadResponse, BatchInvoiceUploadResponse, ErrorResponse


router = APIRouter()


@router.get("/", tags=["system"])
async def root():
    """Root endpoint - API information"""
    return {
        "service": "Invoice Extractor API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@router.get("/health", tags=["system"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# Dependency injection functions

def get_mongo_repository() -> IInvoiceRepository:
    """Dependency injection for MongoDB repository"""
    from ..infrastructure.mongodb_repository import MongoDBInvoiceRepository
    
    return MongoDBInvoiceRepository(
        connection_string=config.MONGODB_URI,
        database_name=config.MONGODB_DATABASE
    )


def get_extract_use_case() -> ExtractInvoiceTextUseCase:
    """Dependency injection for ExtractInvoiceTextUseCase"""
    from ..infrastructure.docling_adapter import DoclingExtractor
    from ..infrastructure.seq_logger import SeqLogger
    from ..infrastructure.observability.prometheus_adapter import PrometheusMetrics
    
    extractor = DoclingExtractor(enable_ocr=config.ENABLE_OCR)
    logger = SeqLogger(
        seq_url=config.SEQ_URL,
        level=config.LOG_LEVEL,
        app_name=config.APP_NAME,
        fallback_to_console=config.LOG_FALLBACK_TO_CONSOLE
    )
    metrics = PrometheusMetrics()
    return ExtractInvoiceTextUseCase(extractor, logger, metrics)


def get_batch_extract_use_case() -> ExtractBatchInvoicesUseCase:
    """Dependency injection for ExtractBatchInvoicesUseCase"""
    from ..infrastructure.docling_adapter import DoclingExtractor
    from ..infrastructure.seq_logger import SeqLogger
    from ..infrastructure.observability.prometheus_adapter import PrometheusMetrics
    
    extractor = DoclingExtractor(enable_ocr=config.ENABLE_OCR)
    logger = SeqLogger(
        seq_url=config.SEQ_URL,
        level=config.LOG_LEVEL,
        app_name=config.APP_NAME,
        fallback_to_console=config.LOG_FALLBACK_TO_CONSOLE
    )
    metrics = PrometheusMetrics()
    return ExtractBatchInvoicesUseCase(extractor, logger, metrics)


@router.post(
    "/api/v1/check",
    response_model=dict,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Check if invoice already exists",
    description="Validate if a document was already processed without extracting text",
    tags=["invoices"]
)
async def check_invoice_exists(
    file: UploadFile = File(..., description="PDF invoice file to check"),
    repository: IInvoiceRepository = Depends(get_mongo_repository)
) -> dict:
    """
    Check if an invoice already exists in MongoDB based on content hash.
    This is a fast operation that doesn't perform text extraction.
    
    Args:
        file: Uploaded PDF file
        repository: Injected MongoDB repository
        
    Returns:
        Dict with exists flag and invoice data if found
    """
    try:
        # Read file content
        content = await file.read()
        
        # Calculate hash and generate UUID (same logic as Invoice.create)
        content_hash = hashlib.sha256(content).hexdigest()
        invoice_id = uuid5(NAMESPACE_OID, content_hash)
        
        # Check if invoice exists in MongoDB
        existing_invoice = await repository.find_by_id(invoice_id)
        
        if existing_invoice:
            return {
                "exists": True,
                "invoice_id": str(invoice_id),
                "content_hash": content_hash,
                "data": {
                    "filename": existing_invoice.filename,
                    "extracted_text": existing_invoice.extracted_text,
                    "extracted_markdown": existing_invoice.extracted_markdown,
                    "processed_at": existing_invoice.processed_at.isoformat() if existing_invoice.processed_at else None
                }
            }
        
        return {
            "exists": False,
            "invoice_id": str(invoice_id),
            "content_hash": content_hash
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Check failed: {str(e)}")


@router.post(
    "/api/v1/extract",
    response_model=InvoiceUploadResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Extract text from a single invoice",
    description="Upload a PDF invoice and extract its text content using Docling",
    tags=["invoices"]
)
async def extract_invoice(
    file: UploadFile = File(..., description="PDF invoice file to process"),
    use_case: ExtractInvoiceTextUseCase = Depends(get_extract_use_case),
    repository: IInvoiceRepository = Depends(get_mongo_repository)
) -> InvoiceUploadResponse:
    """
    Extract text from a single invoice and save to MongoDB
    
    Args:
        file: Uploaded PDF file
        use_case: Injected use case
        repository: Injected MongoDB repository
        
    Returns:
        InvoiceUploadResponse with extracted data
    """
    try:
        # Read file content
        content = await file.read()
        
        # Create invoice entity
        invoice = Invoice.create(
            filename=file.filename or "unknown.pdf",
            content_type=file.content_type or "application/pdf",
            raw_content=content
        )
        
        # Execute use case
        result = await use_case.execute(invoice)
        
        # Save to MongoDB
        await repository.save(invoice)
        
        # Map to DTO
        return InvoiceUploadResponse(
            invoice_id=str(result.invoice_id),
            filename=result.filename,
            content_hash=result.content_hash,
            extracted_text=result.extracted_text,
            extracted_markdown=result.extracted_markdown,
            processed_at=result.processed_at,
            metadata=result.metadata
        )
    
    except UnsupportedFormatException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidInvoiceException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExtractorBusyException as e:
        raise HTTPException(status_code=503, detail=str(e))
    except ExtractionException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@router.post(
    "/api/v1/extract-batch",
    response_model=BatchInvoiceUploadResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Extract text from multiple invoices",
    description="Upload multiple PDF invoices and extract their text content",
    tags=["invoices"]
)
async def extract_batch_invoices(
    files: List[UploadFile] = File(..., description="List of PDF invoice files"),
    use_case: ExtractBatchInvoicesUseCase = Depends(get_batch_extract_use_case),
    repository: IInvoiceRepository = Depends(get_mongo_repository)
) -> BatchInvoiceUploadResponse:
    """
    Extract text from multiple invoices in batch and save to MongoDB
    
    Args:
        files: List of uploaded PDF files
        use_case: Injected use case
        repository: Injected MongoDB repository
        
    Returns:
        BatchInvoiceUploadResponse with all extraction results
    """
    try:
        if not files:
            raise InvalidInvoiceException("No files provided")
        
        # Create invoice entities for all files
        invoices = []
        for file in files:
            content = await file.read()
            invoice = Invoice.create(
                filename=file.filename or "unknown.pdf",
                content_type=file.content_type or "application/pdf",
                raw_content=content
            )
            invoices.append(invoice)
        
        # Execute batch use case
        results = await use_case.execute(invoices)
        
        # Save all invoices to MongoDB
        for invoice in invoices:
            await repository.save(invoice)
        
        # Map to DTOs
        response_results = [
            InvoiceUploadResponse(
                invoice_id=str(result.invoice_id),
                filename=result.filename,
                content_hash=result.content_hash,
                extracted_text=result.extracted_text,
                extracted_markdown=result.extracted_markdown,
                processed_at=result.processed_at,
                metadata=result.metadata
            )
            for result in results
        ]
        
        return BatchInvoiceUploadResponse(
            total_processed=len(response_results),
            results=response_results
        )
    
    except UnsupportedFormatException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidInvoiceException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExtractorBusyException as e:
        raise HTTPException(status_code=503, detail=str(e))
    except ExtractionException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
