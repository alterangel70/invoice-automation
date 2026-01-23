"""
Invoice Extractor API - Main Application Entry Point

Clean Architecture principles:
- domain/: Business entities, value objects, and ports (interfaces)
- application/: Use cases (business logic orchestration)
- infrastructure/: External adapters (Docling, databases, etc.)
- interface_adapters/: Controllers, DTOs, and API definitions
- main.py: Application factory and configuration ONLY
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .interface_adapters.controllers import router


def create_app() -> FastAPI:
    """
    Application factory - Configuration and assembly only.
    No business logic or endpoints defined here.
    """
    app = FastAPI(
        title="Invoice Extractor API",
        description="Extract text from invoice documents using Docling",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Register all routes from controllers
    app.include_router(router)
    
    return app


app = create_app()
