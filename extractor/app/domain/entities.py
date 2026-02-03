"""
Domain entities - Core business objects
"""
import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4, uuid5, NAMESPACE_OID


@dataclass
class Invoice:
    """
    Invoice entity represents a business invoice document
    """
    id: UUID
    filename: str
    content_type: str
    raw_content: bytes
    content_hash: str  # SHA256 hash of raw_content for duplicate detection
    extracted_text: Optional[str] = None
    extracted_markdown: Optional[str] = None
    processed_at: Optional[datetime] = None
    
    @classmethod
    def create(cls, filename: str, content_type: str, raw_content: bytes) -> "Invoice":
        """
        Factory method to create a new Invoice with deterministic UUID based on content.
        Same document content will always generate the same UUID, regardless of filename.
        This enables duplicate detection in MongoDB by using the UUID as _id.
        """
        # Calculate SHA256 hash of content for duplicate detection
        content_hash = hashlib.sha256(raw_content).hexdigest()
        
        # Generate deterministic UUID v5 based on content hash
        # Same content = same UUID, enabling MongoDB duplicate detection
        invoice_id = uuid5(NAMESPACE_OID, content_hash)
        
        return cls(
            id=invoice_id,
            filename=filename,
            content_type=content_type,
            raw_content=raw_content,
            content_hash=content_hash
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
    content_hash: str  # SHA256 hash for duplicate detection
    metadata: Optional[dict] = None
