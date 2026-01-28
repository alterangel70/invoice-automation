"""
FastAPI application factory and configuration
Infrastructure layer - Framework-specific implementation
"""
import time
import uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from prometheus_fastapi_instrumentator import Instrumentator

from ...interface_adapters.controllers import router
from ..seq_logger import SeqLogger


# Global logger instance
logger = SeqLogger(
    seq_url="http://seq:5341",
    level="INFO",
    app_name="invoice-extractor-api",
    fallback_to_console=True
)


async def log_requests(request: Request, call_next):
    """
    Middleware to log all HTTP requests with timing
    """
    # Skip logging for Prometheus metrics endpoints to avoid noise
    if request.url.path in ["/metrics", "/metrics-auto", "/metrics/"]:
        return await call_next(request)
    
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    # Add request_id to state for use in endpoints if needed
    request.state.request_id = request_id
    
    logger.info(
        "HTTP request started",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        client_host=request.client.host if request.client else None
    )
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        
        logger.info(
            "HTTP request completed",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_seconds=round(duration, 3)
        )
        
        return response
    except Exception as e:
        duration = time.time() - start_time
        
        logger.error(
            "HTTP request failed",
            error=e,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            duration_seconds=round(duration, 3)
        )
        raise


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
    
    # Logging middleware (first to capture all requests)
    app.middleware("http")(log_requests)
    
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
    
    # Prometheus metrics endpoint
    metrics_app = make_asgi_app()
    app.mount("/metrics", metrics_app)
    
    # Auto-instrument HTTP metrics
    Instrumentator().instrument(app).expose(app, include_in_schema=False, endpoint="/metrics-auto")
    
    logger.info("FastAPI application created successfully")
    
    return app
