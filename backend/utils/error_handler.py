"""
InterviewAI Error Handling Utilities
Provides decorators and utilities for consistent error handling.
"""

import asyncio
import logging
import time
from functools import wraps
from typing import Any, Callable, Dict, Optional, Type, Union, List

from exceptions.custom_exceptions import InterviewAIException, LLMServiceError
from utils.logger import setup_logger

logger = setup_logger("error_handler")


def handle_exceptions(
    error_mapping: Optional[Dict[Type[Exception], Type[InterviewAIException]]] = None,
    reraise: bool = True,
    log_level: str = "ERROR"
):
    """
    Decorator for handling exceptions with custom error mapping.

    Args:
        error_mapping: Mapping of exception types to custom exceptions
        reraise: Whether to reraise exceptions after handling
        log_level: Logging level for exceptions
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                # Log the exception
                log_func = getattr(logger, log_level.lower())
                log_func(
                    f"Exception in {func.__module__}.{func.__name__}: {str(e)}",
                    exc_info=True,
                    extra={
                        "function": f"{func.__module__}.{func.__name__}",
                        "exception_type": type(e).__name__,
                        "exception_message": str(e)
                    }
                )

                # Apply error mapping if available
                if error_mapping and type(e) in error_mapping:
                    custom_exception = error_mapping[type(e)]
                    raise custom_exception(str(e)) from e
                elif isinstance(e, InterviewAIException):
                    # Already a custom exception, just re-raise
                    if reraise:
                        raise
                    else:
                        logger.warning(f"Caught custom exception: {e.to_dict()}")
                        return None
                else:
                    # Convert to generic InterviewAIException
                    if reraise:
                        raise InterviewAIException(
                            f"An unexpected error occurred in {func.__name__}: {str(e)}",
                            error_code="INTERNAL_ERROR"
                        ) from e
                    else:
                        logger.error(f"Unhandled exception in {func.__name__}: {e}")
                        return None

        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Log the exception
                log_func = getattr(logger, log_level.lower())
                log_func(
                    f"Exception in {func.__module__}.{func.__name__}: {str(e)}",
                    exc_info=True,
                    extra={
                        "function": f"{func.__module__}.{func.__name__}",
                        "exception_type": type(e).__name__,
                        "exception_message": str(e)
                    }
                )

                # Apply error mapping if available
                if error_mapping and type(e) in error_mapping:
                    custom_exception = error_mapping[type(e)]
                    raise custom_exception(str(e)) from e
                elif isinstance(e, InterviewAIException):
                    # Already a custom exception, just re-raise
                    if reraise:
                        raise
                    else:
                        logger.warning(f"Caught custom exception: {e.to_dict()}")
                        return None
                else:
                    # Convert to generic InterviewAIException
                    if reraise:
                        raise InterviewAIException(
                            f"An unexpected error occurred in {func.__name__}: {str(e)}",
                            error_code="INTERNAL_ERROR"
                        ) from e
                    else:
                        logger.error(f"Unhandled exception in {func.__name__}: {e}")
                        return None

        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


# Common error mappings
NETWORK_ERROR_MAPPING = {
    ConnectionError: LLMServiceError,
    TimeoutError: LLMServiceError,
    OSError: LLMServiceError,
}

VALIDATION_ERROR_MAPPING = {
    ValueError: InterviewAIException,
    TypeError: InterviewAIException,
    AttributeError: InterviewAIException,
}

ALL_ERROR_MAPPING = {
    **NETWORK_ERROR_MAPPING,
    **VALIDATION_ERROR_MAPPING,
}


async def retry_on_failure(
    func: Callable,
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Union[Type[Exception], tuple] = Exception,
    jitter: bool = True,
    on_retry: Optional[Callable[[Exception, int], None]] = None
) -> Any:
    """
    Retry a function with exponential backoff.

    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        delay: Initial delay between retries
        backoff: Backoff multiplier
        exceptions: Exception types to retry on
        jitter: Whether to add random jitter to delay
        on_retry: Callback function called on each retry

    Returns:
        Function result if successful

    Raises:
        Last exception if all retries fail
    """
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            return await func()
        except exceptions as e:
            last_exception = e

            if attempt == max_retries:
                logger.error(
                    f"Function {func.__name__} failed after {max_retries} retries. "
                    f"Last error: {str(e)}"
                )
                raise

            # Calculate wait time
            wait_time = delay * (backoff ** attempt)
            if jitter:
                import random
                wait_time *= (0.5 + random.random() * 0.5)

            logger.warning(
                f"Attempt {attempt + 1}/{max_retries + 1} failed for {func.__name__}. "
                f"Retrying in {wait_time:.2f}s. Error: {str(e)}"
            )

            # Call retry callback if provided
            if on_retry:
                try:
                    on_retry(e, attempt + 1)
                except Exception as callback_error:
                    logger.error(f"Retry callback failed: {callback_error}")

            await asyncio.sleep(wait_time)

    # This should never be reached, but just in case
    raise last_exception


def retry_decorator(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Union[Type[Exception], tuple] = Exception,
    jitter: bool = True
):
    """
    Decorator for retrying functions with exponential backoff.

    Args:
        max_retries: Maximum number of retries
        delay: Initial delay between retries
        backoff: Backoff multiplier
        exceptions: Exception types to retry on
        jitter: Whether to add random jitter to delay
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            async def attempt():
                return await func(*args, **kwargs)

            return await retry_on_failure(
                attempt,
                max_retries=max_retries,
                delay=delay,
                backoff=backoff,
                exceptions=exceptions,
                jitter=jitter
            )

        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            async def attempt():
                return func(*args, **kwargs)

            # For sync functions, we need to run in an event loop
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            return loop.run_until_complete(
                retry_on_failure(
                    attempt,
                    max_retries=max_retries,
                    delay=delay,
                    backoff=backoff,
                    exceptions=exceptions,
                    jitter=jitter
                )
            )

        # Return appropriate wrapper
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


class ErrorContext:
    """Context manager for error handling and logging."""

    def __init__(
        self,
        operation: str,
        error_mapping: Optional[Dict[Type[Exception], Type[InterviewAIException]]] = None,
        reraise: bool = True
    ):
        self.operation = operation
        self.error_mapping = error_mapping or {}
        self.reraise = reraise
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        logger.debug(f"Starting operation: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time

        if exc_type is None:
            logger.debug(f"Operation completed successfully: {self.operation} ({duration:.2f}s)")
            return False  # Don't suppress exceptions

        # Handle the exception
        logger.error(
            f"Operation failed: {self.operation} ({duration:.2f}s) - {exc_type.__name__}: {exc_val}",
            exc_info=True
        )

        # Apply error mapping
        if exc_type in self.error_mapping:
            custom_exception = self.error_mapping[exc_type]
            mapped_exception = custom_exception(str(exc_val))
            if self.reraise:
                raise mapped_exception from exc_val
            else:
                logger.info(f"Handled mapped exception: {mapped_exception.to_dict()}")
                return True  # Suppress the original exception

        return False  # Don't suppress other exceptions


def safe_execute(
    func: Callable,
    default_value: Any = None,
    exceptions: Union[Type[Exception], tuple] = Exception,
    log_error: bool = True
) -> Any:
    """
    Safely execute a function, returning default value on exception.

    Args:
        func: Function to execute
        default_value: Default value if function fails
        exceptions: Exception types to catch
        log_error: Whether to log errors

    Returns:
        Function result or default value
    """
    try:
        return func()
    except exceptions as e:
        if log_error:
            logger.error(f"Safe execution failed for {func.__name__}: {e}")
        return default_value


# Commonly used decorators
network_retry = retry_decorator(max_retries=3, delay=1.0, exceptions=(ConnectionError, TimeoutError))
validation_handler = handle_exceptions(VALIDATION_ERROR_MAPPING)
general_handler = handle_exceptions(ALL_ERROR_MAPPING)