"""
Use Cases - Application business logic
"""
import asyncio
import time
from typing import List
from ..domain.entities import Invoice, ExtractionResult
from ..domain.ports import IDocumentExtractor, ILogger, IMetrics
from ..domain.exceptions import InvalidInvoiceException, ExtractionException, ExtractorBusyException


class ExtractInvoiceTextUseCase:
    """
    Use case for extracting text from a single invoice
    """
    
    def __init__(self, document_extractor: IDocumentExtractor, logger: ILogger, metrics: IMetrics):
        self.document_extractor = document_extractor
        self.logger = logger
        self.metrics = metrics
        self._lock = asyncio.Lock()
    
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
            ExtractorBusyException: If extractor is already processing a request
        """
        # Check if extractor is busy (non-blocking check)
        if self._lock.locked():
            raise ExtractorBusyException("Extractor is currently busy processing another request")
        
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
                processed_at=invoice.processed_at,
                content_hash=invoice.content_hash
            )
        
        # Acquire lock to ensure only one extraction at a time
        async with self._lock:
            start_time = time.time()
            self.logger.info(
                "Invoice extraction started",
                invoice_id=str(invoice.id),
                filename=invoice.filename
            )
            
            # Track active extractions
            self.metrics.set_gauge("active_extractions", 1)
        
            # Record invoice size
            self.metrics.record_histogram(
                "invoice_size_bytes",
                len(invoice.raw_content),
                {"content_type": invoice.content_type}
            )
            
            try:
                result = await self.document_extractor.extract(invoice)
                invoice.mark_as_processed(result.extracted_text, result.extracted_markdown)
                
                duration = time.time() - start_time
                
                # Record success metrics
                self.metrics.increment_counter(
                    "invoices_extracted_total",
                    labels={"status": "success", "content_type": invoice.content_type}
                )
                self.metrics.record_histogram(
                    "extraction_duration_seconds",
                    duration,
                    {"content_type": invoice.content_type}
                )
                self.metrics.set_gauge("last_extraction_timestamp", time.time())
                
                self.logger.info(
                    "Invoice extraction completed",
                    invoice_id=str(invoice.id),
                    filename=invoice.filename,
                    duration_seconds=round(duration, 3)
                )
                
                # Return result with content_hash
                return ExtractionResult(
                    invoice_id=invoice.id,
                    filename=invoice.filename,
                    extracted_text=result.extracted_text,
                    extracted_markdown=result.extracted_markdown,
                    processed_at=invoice.processed_at,
                    content_hash=invoice.content_hash
                )
            except Exception as e:
                duration = time.time() - start_time
                
                # Record error metrics
                self.metrics.increment_counter(
                    "invoices_extracted_total",
                    labels={"status": "error", "content_type": invoice.content_type}
                )
                
                self.logger.error(
                    "Invoice extraction failed",
                    error=e,
                    invoice_id=str(invoice.id),
                    filename=invoice.filename,
                    duration_seconds=round(duration, 3)
                )
                raise ExtractionException(f"Failed to extract text from invoice: {str(e)}")
            finally:
                # Decrement active extractions
                self.metrics.set_gauge("active_extractions", 0)


class ExtractBatchInvoicesUseCase:
    """
    Use case for extracting text from multiple invoices
    """
    
    def __init__(self, document_extractor: IDocumentExtractor, logger: ILogger, metrics: IMetrics):
        self.document_extractor = document_extractor
        self.logger = logger
        self.metrics = metrics
        self._lock = asyncio.Lock()
    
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
            ExtractorBusyException: If extractor is already processing a request
        """
        # Check if extractor is busy (non-blocking check)
        if self._lock.locked():
            raise ExtractorBusyException("Extractor is currently busy processing another batch request")
        
        if not invoices:
            raise InvalidInvoiceException("No invoices provided")
        
        for invoice in invoices:
            if not invoice.raw_content:
                raise InvalidInvoiceException(f"Invoice {invoice.filename} has no content")
        
        # Acquire lock to ensure only one batch extraction at a time
        async with self._lock:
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
                
                # Record batch success metrics
                self.metrics.increment_counter(
                    "batch_extractions_total",
                    labels={"status": "success"}
                )
                
                self.logger.info(
                    "Batch extraction completed",
                    invoice_count=len(invoices),
                    duration_seconds=round(duration, 3)
                )
                return results
            except Exception as e:
                duration = time.time() - start_time
                
                # Record batch error metrics
                self.metrics.increment_counter(
                    "batch_extractions_total",
                    labels={"status": "error"}
                )
                
                self.logger.error(
                    "Batch extraction failed",
                    error=e,
                    invoice_count=len(invoices),
                    duration_seconds=round(duration, 3)
                )
                raise ExtractionException(f"Failed to extract batch invoices: {str(e)}")
