"""
Logging configuration for the Alarm Analysis API
Provides structured logging with file rotation and console output
"""

import sys
import logging
from pathlib import Path
from loguru import logger as loguru_logger
from typing import Optional

from utils.config import get_settings, get_logs_dir

class APILogger:
    """Custom logger for the application using Loguru"""

    def __init__(self, name: str = "alarm_api"):
        self.name = name
        self.settings = get_settings()
        self._setup_logger()

    def _setup_logger(self):
        """Configure Loguru logger"""
        # Remove default handler
        loguru_logger.remove()

        # Console handler with color
        loguru_logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=self.settings.log_level,
            colorize=True,
            backtrace=True,
            diagnose=True
        )

        # File handler with rotation
        log_file = get_logs_dir() / self.settings.log_file
        loguru_logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=self.settings.log_level,
            rotation=self.settings.log_rotation,
            retention=self.settings.log_retention,
            compression="zip",
            backtrace=True,
            diagnose=True
        )

        # Error file handler
        error_log_file = get_logs_dir() / "error.log"
        loguru_logger.add(
            error_log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            rotation=self.settings.log_rotation,
            retention=self.settings.log_retention,
            compression="zip",
            backtrace=True,
            diagnose=True
        )

    def get_logger(self, name: Optional[str] = None):
        """Get a logger instance"""
        logger_name = f"{self.name}.{name}" if name else self.name
        return loguru_logger.bind(name=logger_name)

# Standard logging configuration for compatibility
def setup_standard_logging():
    """Setup standard Python logging for third-party libraries"""
    settings = get_settings()

    # Configure standard logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

    # Reduce noise from some libraries
    logging.getLogger('uvicorn').setLevel(logging.WARNING)
    logging.getLogger('uvicorn.access').setLevel(logging.WARNING)
    logging.getLogger('fastapi').setLevel(logging.INFO)
    logging.getLogger('transformers').setLevel(logging.WARNING)
    logging.getLogger('torch').setLevel(logging.WARNING)

# Log context managers for request tracking
class RequestLogger:
    """Context manager for logging request information"""

    def __init__(self, request_id: str, endpoint: str, method: str):
        self.request_id = request_id
        self.endpoint = endpoint
        self.method = method
        self.logger = loguru_logger.bind(
            request_id=request_id,
            endpoint=endpoint,
            method=method
        )

    def __enter__(self):
        self.logger.info(f"Request started: {self.method} {self.endpoint}")
        return self.logger

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.logger.info("Request completed successfully")
        else:
            self.logger.error(f"Request failed: {exc_type.__name__}: {exc_val}")
        return False

# Performance logging
class PerformanceLogger:
    """Logger for performance metrics"""

    def __init__(self):
        self.logger = loguru_logger.bind(component="performance")

    def log_model_loading(self, load_time: float, model_info: dict):
        """Log model loading performance"""
        self.logger.info(
            f"Model loaded in {load_time:.2f}s | "
            f"Model: {model_info.get('model_name')} | "
            f"Device: {model_info.get('device')} | "
            f"4-bit: {model_info.get('use_4bit')}"
        )

    def log_inference_time(self, prompt_length: int, response_length: int, inference_time: float):
        """Log inference performance"""
        tokens_per_second = (prompt_length + response_length) / inference_time if inference_time > 0 else 0
        self.logger.info(
            f"Inference completed | "
            f"Prompt: {prompt_length} chars | "
            f"Response: {response_length} chars | "
            f"Time: {inference_time:.2f}s | "
            f"Speed: {tokens_per_second:.1f} chars/s"
        )

    def log_api_response(self, endpoint: str, status_code: int, response_time: float):
        """Log API response performance"""
        self.logger.info(
            f"API Response | "
            f"Endpoint: {endpoint} | "
            f"Status: {status_code} | "
            f"Time: {response_time:.3f}s"
        )

# Error logging
class ErrorLogger:
    """Specialized logger for errors"""

    def __init__(self):
        self.logger = loguru_logger.bind(component="errors")

    def log_model_error(self, error: Exception, context: dict = None):
        """Log model-related errors"""
        self.logger.error(
            f"Model error: {type(error).__name__}: {str(error)}",
            **(context or {})
        )

    def log_api_error(self, error: Exception, request_data: dict = None):
        """Log API-related errors"""
        self.logger.error(
            f"API error: {type(error).__name__}: {str(error)}",
            **(request_data or {})
        )

    def log_validation_error(self, error: Exception, data: dict = None):
        """Log data validation errors"""
        self.logger.warning(
            f"Validation error: {type(error).__name__}: {str(error)}",
            **(data or {})
        )

# System health logging
class HealthLogger:
    """Logger for system health monitoring"""

    def __init__(self):
        self.logger = loguru_logger.bind(component="health")

    def log_startup(self, settings: dict):
        """Log application startup"""
        self.logger.info(
            f"Application starting | "
            f"Environment: {settings.get('environment')} | "
            f"Version: {settings.get('app_version')} | "
            f"Port: {settings.get('port')}"
        )

    def log_shutdown(self, reason: str = "normal"):
        """Log application shutdown"""
        self.logger.info(f"Application shutting down ({reason})")

    def log_health_status(self, status: dict):
        """Log system health status"""
        self.logger.info(
            f"Health check | "
            f"Status: {status.get('status')} | "
            f"Model loaded: {status.get('model_loaded')} | "
            f"GPU available: {status.get('gpu_available')} | "
            f"Knowledge base: {status.get('knowledge_base_loaded')}"
        )

# Global logger instances
app_logger = APILogger()
performance_logger = PerformanceLogger()
error_logger = ErrorLogger()
health_logger = HealthLogger()

def get_logger(name: Optional[str] = None):
    """Get a logger instance"""
    return app_logger.get_logger(name)

# Initialize logging on module import
setup_standard_logging()