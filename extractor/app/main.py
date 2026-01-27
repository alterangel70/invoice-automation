"""
Invoice Extractor API - Main Application Entry Point

Clean Architecture layers:
- domain/: Business entities, value objects, and ports (interfaces)
- application/: Use cases (business logic orchestration)
- interface_adapters/: Controllers (HTTP routing), DTOs, presenters
- infrastructure/: Framework setup (FastAPI), external adapters (Docling, databases)
- main.py: Minimal entry point - just imports and exposes the app
"""
from .infrastructure.web.app import create_app

# Application instance for Uvicorn
app = create_app()
