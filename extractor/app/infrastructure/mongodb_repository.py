"""
MongoDB Repository - Implements IInvoiceRepository using MongoDB
"""
from typing import Optional
from uuid import UUID
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from ..domain.entities import Invoice
from ..domain.ports import IInvoiceRepository


class MongoDBInvoiceRepository(IInvoiceRepository):
    """
    MongoDB implementation of invoice repository using Motor (async driver)
    """
    
    def __init__(self, connection_string: str, database_name: str = "invoice_extractor"):
        """
        Initialize MongoDB repository
        
        Args:
            connection_string: MongoDB connection URI
            database_name: Name of the database to use
        """
        self.client: AsyncIOMotorClient = AsyncIOMotorClient(connection_string)
        self.db: AsyncIOMotorDatabase = self.client[database_name]
        self.collection = self.db["invoices"]
    
    async def find_by_id(self, invoice_id: UUID) -> Optional[Invoice]:
        """
        Find an invoice by its ID
        
        Args:
            invoice_id: UUID of the invoice
            
        Returns:
            Invoice if found, None otherwise
        """
        doc = await self.collection.find_one({"_id": str(invoice_id)})
        
        if not doc:
            return None
        
        # Reconstruct Invoice entity from MongoDB document
        return Invoice(
            id=UUID(doc["_id"]),
            filename=doc["filename"],
            content_type=doc["content_type"],
            raw_content=doc["raw_content"],
            content_hash=doc["content_hash"],
            extracted_text=doc.get("extracted_text"),
            extracted_markdown=doc.get("extracted_markdown"),
            processed_at=doc.get("processed_at")
        )
    
    async def save(self, invoice: Invoice) -> None:
        """
        Save or update an invoice
        
        Args:
            invoice: Invoice entity to save
        """
        document = {
            "_id": str(invoice.id),
            "filename": invoice.filename,
            "content_type": invoice.content_type,
            "raw_content": invoice.raw_content,
            "content_hash": invoice.content_hash,
            "extracted_text": invoice.extracted_text,
            "extracted_markdown": invoice.extracted_markdown,
            "processed_at": invoice.processed_at
        }
        
        # Upsert: update if exists, insert if not
        await self.collection.replace_one(
            {"_id": str(invoice.id)},
            document,
            upsert=True
        )
    
    async def exists(self, invoice_id: UUID) -> bool:
        """
        Check if an invoice exists
        
        Args:
            invoice_id: UUID of the invoice
            
        Returns:
            True if invoice exists, False otherwise
        """
        count = await self.collection.count_documents({"_id": str(invoice_id)})
        return count > 0
    
    async def close(self):
        """Close MongoDB connection"""
        self.client.close()
