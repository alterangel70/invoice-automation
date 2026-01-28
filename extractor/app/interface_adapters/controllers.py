"""
FastAPI controllers/routers for invoice extraction
"""
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from ..domain.entities import Invoice
from ..domain.exceptions import (
    InvalidInvoiceException,
    ExtractionException,
    UnsupportedFormatException
)
from ..application.use_cases import (
    ExtractInvoiceTextUseCase,
    ExtractBatchInvoicesUseCase
)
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

def get_extract_use_case() -> ExtractInvoiceTextUseCase:
    """Dependency injection for ExtractInvoiceTextUseCase"""
    from ..infrastructure.docling_adapter import DoclingExtractor
    from ..infrastructure.seq_logger import SeqLogger
    from ..infrastructure.observability.prometheus_adapter import PrometheusMetrics
    
    extractor = DoclingExtractor(enable_ocr=True)
    logger = SeqLogger(
        seq_url="http://seq:5341",
        level="INFO",
        app_name="invoice-extractor",
        fallback_to_console=True
    )
    metrics = PrometheusMetrics()
    return ExtractInvoiceTextUseCase(extractor, logger, metrics)


def get_batch_extract_use_case() -> ExtractBatchInvoicesUseCase:
    """Dependency injection for ExtractBatchInvoicesUseCase"""
    from ..infrastructure.docling_adapter import DoclingExtractor
    from ..infrastructure.seq_logger import SeqLogger
    from ..infrastructure.observability.prometheus_adapter import PrometheusMetrics
    
    extractor = DoclingExtractor(enable_ocr=True)
    logger = SeqLogger(
        seq_url="http://seq:5341",
        level="INFO",
        app_name="invoice-extractor",
        fallback_to_console=True
    )
    metrics = PrometheusMetrics()
    return ExtractBatchInvoicesUseCase(extractor, logger, metrics)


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
    use_case: ExtractInvoiceTextUseCase = Depends(get_extract_use_case)
) -> InvoiceUploadResponse:
    """
    Extract text from a single invoice
    
    Args:
        file: Uploaded PDF file
        use_case: Injected use case
        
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
        
        # Map to DTO
        return InvoiceUploadResponse(
            invoice_id=str(result.invoice_id),
            filename=result.filename,
            extracted_text=result.extracted_text,
            extracted_markdown=result.extracted_markdown,
            processed_at=result.processed_at,
            metadata=result.metadata
        )
    
    except UnsupportedFormatException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidInvoiceException as e:
        raise HTTPException(status_code=400, detail=str(e))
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
    use_case: ExtractBatchInvoicesUseCase = Depends(get_batch_extract_use_case)
) -> BatchInvoiceUploadResponse:
    """
    Extract text from multiple invoices in batch
    
    Args:
        files: List of uploaded PDF files
        use_case: Injected use case
        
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
        
        # Map to DTOs
        response_results = [
            InvoiceUploadResponse(
                invoice_id=str(result.invoice_id),
                filename=result.filename,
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
    except ExtractionException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
