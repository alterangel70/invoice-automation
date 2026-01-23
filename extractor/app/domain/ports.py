"""
Domain ports - Interfaces for external dependencies
"""
from abc import ABC, abstractmethod
from typing import List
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
