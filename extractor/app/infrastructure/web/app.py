"""
FastAPI application factory and configuration
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ...interface_adapters.controllers import router


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.
    Returns:
        FastAPI: Configured FastAPI application instance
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
    
    # Register all routes from interface adapters
    app.include_router(router)
    
    return app
