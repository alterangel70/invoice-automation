"""
Domain ports - Interfaces for external dependencies
"""
from abc import ABC, abstractmethod
from typing import List, Any, Dict, Optional
from uuid import UUID
from .entities import Invoice, ExtractionResult


class IDocumentExtractor(ABC): # ABC == Abstract Base Class
    """
    Port for document text extraction service
    """
    
    @abstractmethod
    async def extract(self, invoice: Invoice) -> ExtractionResult:
        """
        Extract text and structured data from an invoice
        
        Args:
            invoice: Invoice entity with raw content
            
        Returns:
            ExtractionResult with extracted text and markdown
        """
        pass
    
    @abstractmethod
    async def extract_batch(self, invoices: List[Invoice]) -> List[ExtractionResult]:
        """
        Extract text from multiple invoices
        
        Args:
            invoices: List of Invoice entities
            
        Returns:
            List of ExtractionResult
        """
        pass


class ILogger(ABC):
    """
    Port for structured logging service
    """
    
    @abstractmethod
    def info(self, message: str, **context: Any) -> None:
        """Log informational message with structured context"""
        pass
    
    @abstractmethod
    def error(self, message: str, error: Optional[Exception] = None, **context: Any) -> None:
        """Log error message with exception and structured context"""
        pass
    
    @abstractmethod
    def warning(self, message: str, **context: Any) -> None:
        """Log warning message with structured context"""
        pass


class IMetrics(ABC):
    """
    Port for metrics collection service
    """
    
    @abstractmethod
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None) -> None:
        """Increment a counter metric"""
        pass
    
    @abstractmethod
    def record_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a value in a histogram metric"""
        pass
    
    @abstractmethod
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Set a gauge metric to a specific value"""
        pass


class IInvoiceRepository(ABC):
    """
    Port for invoice persistence/storage
    """
    
    @abstractmethod
    async def find_by_id(self, invoice_id: UUID) -> Optional[Invoice]:
        """
        Find an invoice by its ID
        
        Args:
            invoice_id: UUID of the invoice
            
        Returns:
            Invoice if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def save(self, invoice: Invoice) -> None:
        """
        Save or update an invoice
        
        Args:
            invoice: Invoice entity to save
        """
        pass
    
    @abstractmethod
    async def exists(self, invoice_id: UUID) -> bool:
        """
        Check if an invoice exists
        
        Args:
            invoice_id: UUID of the invoice
            
        Returns:
            True if invoice exists, False otherwise
        """
        pass
