"""
Domain entities - Core business objects
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Invoice:
    """
    Invoice entity represents a business invoice document
    """
    id: UUID
    filename: str
    content_type: str
    raw_content: bytes
    extracted_text: Optional[str] = None
    extracted_markdown: Optional[str] = None
    processed_at: Optional[datetime] = None
    
    @classmethod
    def create(cls, filename: str, content_type: str, raw_content: bytes) -> "Invoice":
        """Factory method to create a new Invoice"""
        return cls(
            id=uuid4(),
            filename=filename,
            content_type=content_type,
            raw_content=raw_content
        )
    
    def mark_as_processed(self, extracted_text: str, extracted_markdown: str) -> None:
        """Mark invoice as processed with extracted data"""
        self.extracted_text = extracted_text
        self.extracted_markdown = extracted_markdown
        self.processed_at = datetime.utcnow()
    
    def is_processed(self) -> bool:
        """Check if invoice has been processed"""
        return self.extracted_text is not None


@dataclass
class ExtractionResult:
    """
    Result of text extraction from an invoice
    """
    invoice_id: UUID
    filename: str
    extracted_text: str
    extracted_markdown: str
    processed_at: datetime
    metadata: Optional[dict] = None
