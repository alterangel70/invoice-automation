"""
Use Cases - Application business logic
"""
import time
from typing import List
from ..domain.entities import Invoice, ExtractionResult
from ..domain.ports import IDocumentExtractor, ILogger
from ..domain.exceptions import InvalidInvoiceException, ExtractionException


class ExtractInvoiceTextUseCase:
    """
    Use case for extracting text from a single invoice
    """
    
    def __init__(self, document_extractor: IDocumentExtractor, logger: ILogger):
        self.document_extractor = document_extractor
        self.logger = logger
    
    async def execute(self, invoice: Invoice) -> ExtractionResult:
        """
        Execute the use case
        
        Args:
            invoice: Invoice entity to process
        Returns:
            ExtractionResult with extracted data  
        Raises:
            InvalidInvoiceException: If invoice is invalid
            ExtractionException: If extraction fails
        """
        if not invoice.raw_content:
            raise InvalidInvoiceException("Invoice has no content")
        
        if invoice.is_processed():
            # Return cached result if already processed
            self.logger.info(
                "Invoice already processed",
                invoice_id=str(invoice.id),
                filename=invoice.filename
            )
            return ExtractionResult(
                invoice_id=invoice.id,
                filename=invoice.filename,
                extracted_text=invoice.extracted_text,
                extracted_markdown=invoice.extracted_markdown,
                processed_at=invoice.processed_at
            )
        
        start_time = time.time()
        self.logger.info(
            "Invoice extraction started",
            invoice_id=str(invoice.id),
            filename=invoice.filename
        )
        
        try:
            result = await self.document_extractor.extract(invoice)
            invoice.mark_as_processed(result.extracted_text, result.extracted_markdown)
            
            duration = time.time() - start_time
            self.logger.info(
                "Invoice extraction completed",
                invoice_id=str(invoice.id),
                filename=invoice.filename,
                duration_seconds=round(duration, 3)
            )
            return result
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(
                "Invoice extraction failed",
                error=e,
                invoice_id=str(invoice.id),
                filename=invoice.filename,
                duration_seconds=round(duration, 3)
            )
            raise ExtractionException(f"Failed to extract text from invoice: {str(e)}")


class ExtractBatchInvoicesUseCase:
    """
    Use case for extracting text from multiple invoices
    """
    
    def __init__(self, document_extractor: IDocumentExtractor, logger: ILogger):
        self.document_extractor = document_extractor
        self.logger = logger
    
    async def execute(self, invoices: List[Invoice]) -> List[ExtractionResult]:
        """
        Execute batch extraction
        
        Args:
            invoices: List of Invoice entities to process
            
        Returns:
            List of ExtractionResult
            
        Raises:
            InvalidInvoiceException: If any invoice is invalid
            ExtractionException: If extraction fails
        """
        if not invoices:
            raise InvalidInvoiceException("No invoices provided")
        
        for invoice in invoices:
            if not invoice.raw_content:
                raise InvalidInvoiceException(f"Invoice {invoice.filename} has no content")
        
        start_time = time.time()
        self.logger.info(
            "Batch extraction started",
            invoice_count=len(invoices)
        )
        
        try:
            results = await self.document_extractor.extract_batch(invoices)
            
            # Mark all invoices as processed
            for invoice, result in zip(invoices, results):
                invoice.mark_as_processed(result.extracted_text, result.extracted_markdown)
            
            duration = time.time() - start_time
            self.logger.info(
                "Batch extraction completed",
                invoice_count=len(invoices),
                duration_seconds=round(duration, 3)
            )
            return results
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(
                "Batch extraction failed",
                error=e,
                invoice_count=len(invoices),
                duration_seconds=round(duration, 3)
            )
            raise ExtractionException(f"Failed to extract batch invoices: {str(e)}")
