"""
Domain exceptions
"""


class DomainException(Exception):
    """Base exception for domain layer"""
    pass


class InvalidInvoiceException(DomainException):
    """Raised when invoice data is invalid"""
    pass


class ExtractionException(DomainException):
    """Raised when text extraction fails"""
    pass


class UnsupportedFormatException(DomainException):
    """Raised when file format is not supported"""
    pass


class ExtractorBusyException(DomainException):
    """Raised when extractor is already processing a request"""
    pass
