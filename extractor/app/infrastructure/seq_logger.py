"""
SEQ Logger Adapter - Infrastructure implementation
"""
import logging
import sys
from typing import Any, Optional

from ..domain.ports import ILogger


class SeqLogger(ILogger):
    """
    Structured logging adapter for SEQ with console fallback
    """
    
    def __init__(
        self,
        seq_url: str = "http://seq:5341",
        api_key: Optional[str] = None,
        level: str = "INFO",
        app_name: str = "invoice-extractor",
        fallback_to_console: bool = True
    ):
        """
        Initialize SEQ logger with fallback to console
        
        Args:
            seq_url: SEQ server URL
            api_key: Optional API key for SEQ authentication
            level: Logging level (DEBUG, INFO, WARNING, ERROR)
            app_name: Application name for SEQ
            fallback_to_console: If True, logs to console if SEQ is unavailable
        """
        self.logger = logging.getLogger(app_name)
        self.logger.setLevel(getattr(logging, level.upper()))
        self.fallback_to_console = fallback_to_console
        
        # Try to configure SEQ
        try:
            import seqlog
            seqlog.log_to_seq(
                server_url=seq_url,
                api_key=api_key,
                level=getattr(logging, level.upper()),
                batch_size=10,
                auto_flush_timeout=2,
                override_root_logger=False
            )
            self.seq_available = True
            self._log_info("SEQ logger initialized successfully", seq_url=seq_url)
            
        except Exception as e:
            self.seq_available = False
            # Fallback to console if SEQ is not available
            if fallback_to_console:
                console_handler = logging.StreamHandler(sys.stdout)
                console_handler.setLevel(getattr(logging, level.upper()))
                formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                )
                console_handler.setFormatter(formatter)
                self.logger.addHandler(console_handler)
                self.logger.warning(
                    f"SEQ not available, using console fallback: {str(e)}"
                )
    
    def _log_info(self, message: str, **context: Any) -> None:
        """Internal method to log without recursion"""
        if self.seq_available:
            # Format message with context for SEQ
            properties = {k: v for k, v in context.items()}
            self.logger.info(message, extra=properties)
        else:
            # Simple console logging
            ctx = " | ".join(f"{k}={v}" for k, v in context.items())
            self.logger.info(f"{message} {ctx if ctx else ''}")
    
    def info(self, message: str, **context: Any) -> None:
        """Log informational message with structured context"""
        if self.seq_available:
            # seqlog expects properties as extra dict
            properties = {k: v for k, v in context.items()}
            self.logger.info(message, extra=properties)
        else:
            # Simple console logging
            ctx = " | ".join(f"{k}={v}" for k, v in context.items())
            self.logger.info(f"{message} {ctx if ctx else ''}")
    
    def error(self, message: str, error: Optional[Exception] = None, **context: Any) -> None:
        """Log error message with exception and structured context"""
        if error:
            context['error_type'] = type(error).__name__
            context['error_message'] = str(error)
        
        if self.seq_available:
            properties = {k: v for k, v in context.items()}
            self.logger.error(message, extra=properties, exc_info=error is not None)
        else:
            ctx = " | ".join(f"{k}={v}" for k, v in context.items())
            self.logger.error(f"{message} {ctx if ctx else ''}", exc_info=error is not None)
    
    def warning(self, message: str, **context: Any) -> None:
        """Log warning message with structured context"""
        if self.seq_available:
            properties = {k: v for k, v in context.items()}
            self.logger.warning(message, extra=properties)
        else:
            ctx = " | ".join(f"{k}={v}" for k, v in context.items())
            self.logger.warning(f"{message} {ctx if ctx else ''}")


class ConsoleLogger(ILogger):
    """
    Simple console logger for development
    """
    
    def __init__(self, level: str = "INFO"):
        self.logger = logging.getLogger("console")
        self.logger.setLevel(getattr(logging, level.upper()))
        
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(getattr(logging, level.upper()))
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def info(self, message: str, **context: Any) -> None:
        """Log info with context"""
        ctx = " | ".join(f"{k}={v}" for k, v in context.items())
        self.logger.info(f"{message} {ctx if ctx else ''}")
    
    def error(self, message: str, error: Optional[Exception] = None, **context: Any) -> None:
        """Log error with context"""
        ctx = " | ".join(f"{k}={v}" for k, v in context.items())
        self.logger.error(f"{message} {ctx if ctx else ''}", exc_info=error is not None)
    
    def warning(self, message: str, **context: Any) -> None:
        """Log warning with context"""
        ctx = " | ".join(f"{k}={v}" for k, v in context.items())
        self.logger.warning(f"{message} {ctx if ctx else ''}")
