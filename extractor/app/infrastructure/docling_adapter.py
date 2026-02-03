"""
Docling adapter - Implements IDocumentExtractor using Docling library
"""
import tempfile
import warnings
from pathlib import Path
from typing import List
from datetime import datetime

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.document_converter import PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions

from ..domain.entities import Invoice, ExtractionResult
from ..domain.ports import IDocumentExtractor
from ..domain.exceptions import ExtractionException, UnsupportedFormatException

# Suppress deprecation warnings from docling_core
warnings.filterwarnings("ignore", message=".*strict_text.*", category=DeprecationWarning)


class DoclingExtractor(IDocumentExtractor):
    """
    Implementation of IDocumentExtractor using Docling library
    """
    
    SUPPORTED_FORMATS = {"application/pdf", "application/octet-stream"}
    
    def __init__(self, enable_ocr: bool = True):
        """
        Initialize Docling extractor
        
        Args:
            enable_ocr: Enable OCR for scanned documents
        """
        self.enable_ocr = enable_ocr
        self._converter = None
    
    def _get_converter(self) -> DocumentConverter:
        """Lazy initialization of DocumentConverter"""
        if self._converter is None:
            pipeline_options = PdfPipelineOptions()
            pipeline_options.do_ocr = self.enable_ocr
            
            self._converter = DocumentConverter(
                format_options={
                    InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
                }
            )
        return self._converter
    
    async def extract(self, invoice: Invoice) -> ExtractionResult:
        """
        Extract text from a single invoice using Docling
        
        Args:
            invoice: Invoice entity with raw PDF content
            
        Returns:
            ExtractionResult with extracted text and markdown
            
        Raises:
            UnsupportedFormatException: If file format is not supported
            ExtractionException: If extraction fails
        """
        if invoice.content_type not in self.SUPPORTED_FORMATS:
            raise UnsupportedFormatException(
                f"Unsupported format: {invoice.content_type}. "
                f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
            )
        
        tmp_path = None
        try:
            # Save to temporary file
            suffix = Path(invoice.filename).suffix or ".pdf"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(invoice.raw_content)
                tmp_path = tmp.name
            
            # Convert document
            converter = self._get_converter()
            result = converter.convert(tmp_path)
            doc = result.document
            
            # Extract text and markdown
            markdown = doc.export_to_markdown()
            text = doc.export_to_text()
            
            return ExtractionResult(
                invoice_id=invoice.id,
                filename=invoice.filename,
                extracted_text=text,
                extracted_markdown=markdown,
                processed_at=datetime.utcnow(),
                content_hash=invoice.content_hash,
                metadata={
                    "content_type": invoice.content_type,
                    "ocr_enabled": self.enable_ocr
                }
            )
        except UnsupportedFormatException:
            raise
        except Exception as e:
            raise ExtractionException(f"Docling extraction failed for {invoice.filename}: {str(e)}")
        finally:
            # Clean up temporary file
            if tmp_path:
                try:
                    Path(tmp_path).unlink(missing_ok=True)
                except Exception:
                    pass
    
    async def extract_batch(self, invoices: List[Invoice]) -> List[ExtractionResult]:
        """
        Extract text from multiple invoices
        
        Args:
            invoices: List of Invoice entities
            
        Returns:
            List of ExtractionResult
        """
        results = []
        for invoice in invoices:
            result = await self.extract(invoice)
            results.append(result)
        return results
