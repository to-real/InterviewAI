"""
InterviewAI Logging System
Structured logging with console and file output, performance monitoring.
"""

import logging
import sys
import time
import json
from pathlib import Path
from functools import wraps
from typing import Any, Callable, Optional
from datetime import datetime

from config.settings import settings


def setup_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Setup a structured logger with console and file handlers.

    Args:
        name: Logger name
        level: Logging level (defaults to settings.log_level)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # Set logging level
    log_level = level or settings.log_level
    logger.setLevel(getattr(logging, log_level.upper()))

    # Create formatters
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )

    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.INFO)
    logger.addHandler(console_handler)

    # File handler
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(exist_ok=True)

    file_handler = logging.FileHandler(
        log_dir / f"{name}.log",
        encoding='utf-8'
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)

    return logger


def log_performance(func: Callable) -> Callable:
    """
    Decorator to log function performance metrics.

    Args:
        func: Function to be decorated

    Returns:
        Decorated function with performance logging
    """
    logger = setup_logger(f"performance.{func.__module__}.{func.__name__}")

    @wraps(func)
    async def async_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        function_name = f"{func.__module__}.{func.__name__}"

        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time

            logger.info(
                f"✅ {function_name} completed in {duration:.2f}s",
                extra={
                    "function": function_name,
                    "duration": duration,
                    "status": "success"
                }
            )

            return result

        except Exception as e:
            duration = time.time() - start_time

            logger.error(
                f"❌ {function_name} failed after {duration:.2f}s: {str(e)}",
                extra={
                    "function": function_name,
                    "duration": duration,
                    "status": "error",
                    "error": str(e)
                }
            )

            raise

    @wraps(func)
    def sync_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        function_name = f"{func.__module__}.{func.__name__}"

        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time

            logger.info(
                f"✅ {function_name} completed in {duration:.2f}s",
                extra={
                    "function": function_name,
                    "duration": duration,
                    "status": "success"
                }
            )

            return result

        except Exception as e:
            duration = time.time() - start_time

            logger.error(
                f"❌ {function_name} failed after {duration:.2f}s: {str(e)}",
                extra={
                    "function": function_name,
                    "duration": duration,
                    "status": "error",
                    "error": str(e)
                }
            )

            raise

    # Return appropriate wrapper based on function type
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    else:
        return sync_wrapper


class StructuredLogger:
    """Structured logger for consistent log formatting."""

    def __init__(self, name: str):
        self.logger = setup_logger(name)
        self.name = name

    def log_api_call(self, endpoint: str, method: str, duration: float, status_code: int = 200):
        """Log API call metrics."""
        self.logger.info(
            f"API {method} {endpoint} - {status_code} - {duration:.2f}s",
            extra={
                "type": "api_call",
                "endpoint": endpoint,
                "method": method,
                "duration": duration,
                "status_code": status_code,
                "timestamp": datetime.now().isoformat()
            }
        )

    def log_agent_action(self, agent: str, action: str, duration: float, success: bool = True):
        """Log agent action metrics."""
        status = "success" if success else "error"
        self.logger.info(
            f"Agent {agent} - {action} - {status} - {duration:.2f}s",
            extra={
                "type": "agent_action",
                "agent": agent,
                "action": action,
                "duration": duration,
                "status": status,
                "timestamp": datetime.now().isoformat()
            }
        )

    def log_error(self, error: Exception, context: str = ""):
        """Log error with context."""
        self.logger.error(
            f"Error in {context}: {str(error)}",
            extra={
                "type": "error",
                "context": context,
                "error_type": type(error).__name__,
                "error_message": str(error),
                "timestamp": datetime.now().isoformat()
            },
            exc_info=True
        )


# Create structured loggers for different components
main_logger = StructuredLogger("main")
api_logger = StructuredLogger("api")
agent_logger = StructuredLogger("agents")