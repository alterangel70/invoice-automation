"""
Centralized Configuration for Invoice Extractor Application
Loads settings from environment variables with sensible defaults
"""
import os
from typing import Literal
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables"""
    
    # === API Settings ===
    APP_NAME: str = os.getenv("APP_NAME", "invoice-extractor")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8020"))
    
    # === MongoDB Settings ===
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DATABASE: str = os.getenv("MONGODB_DATABASE", "invoice_extractor")
    MONGODB_COLLECTION: str = os.getenv("MONGODB_COLLECTION", "invoices")
    
    # === SEQ Logging Settings ===
    SEQ_URL: str = os.getenv("SEQ_URL", "http://seq:5341")
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = os.getenv("LOG_LEVEL", "INFO")
    LOG_FALLBACK_TO_CONSOLE: bool = os.getenv("LOG_FALLBACK_TO_CONSOLE", "true").lower() == "true"
    
    # === Docling/OCR Settings ===
    ENABLE_OCR: bool = os.getenv("ENABLE_OCR", "true").lower() == "true"
    
    # === CORS Settings ===
    CORS_ENABLED: bool = os.getenv("CORS_ENABLED", "true").lower() == "true"
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # === Prometheus Settings ===
    PROMETHEUS_ENABLED: bool = os.getenv("PROMETHEUS_ENABLED", "true").lower() == "true"
    
    @classmethod
    def get_mongodb_connection_string(cls) -> str:
        """Get MongoDB connection string"""
        return cls.MONGODB_URI
    
    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development mode"""
        return os.getenv("ENVIRONMENT", "development").lower() == "development"
    
    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production mode"""
        return os.getenv("ENVIRONMENT", "development").lower() == "production"


# Singleton instance
config = Config()
