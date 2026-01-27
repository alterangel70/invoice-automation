"""
Domain ports - Interfaces for external dependencies
"""
from abc import ABC, abstractmethod
from typing import List, Any, Dict, Optional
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
