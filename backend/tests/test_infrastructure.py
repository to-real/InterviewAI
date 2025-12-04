"""
Test InterviewAI Infrastructure Components
Tests configuration, logging, cost tracking, and error handling.
"""

import pytest
import tempfile
import os
from pathlib import Path

from config.settings import Settings
from utils.logger import setup_logger, log_performance
from utils.cost_tracker import CostTracker, APICall
from utils.error_handler import handle_exceptions, ErrorContext, safe_execute
from exceptions.custom_exceptions import (
    InterviewAIException,
    ConfigurationError,
    LLMServiceError
)


class TestConfiguration:
    """Test configuration management."""

    def test_settings_validation(self):
        """Test that settings validation works correctly."""
        # This should raise an error due to missing API key
        with pytest.raises(ValueError, match="Missing required configuration"):
            Settings(anthropic_api_key="")

    def test_settings_with_valid_config(self):
        """Test settings with valid configuration."""
        settings = Settings(
            anthropic_api_key="test-key",
            debug=True,
            log_level="DEBUG"
        )
        assert settings.anthropic_api_key == "test-key"
        assert settings.debug is True
        assert settings.log_level == "DEBUG"

    def test_cors_origins_parsing(self):
        """Test CORS origins parsing."""
        settings = Settings(
            anthropic_api_key="test-key",
            cors_origins="http://localhost:3000,http://127.0.0.1:3000"
        )
        origins = settings.cors_origins_list
        assert "http://localhost:3000" in origins
        assert "http://127.0.0.1:3000" in origins


class TestLogging:
    """Test logging system."""

    def test_logger_setup(self):
        """Test logger setup."""
        logger = setup_logger("test_logger", "INFO")
        assert logger.name == "test_logger"
        assert logger.level == 20  # INFO level

    def test_performance_logging(self, caplog):
        """Test performance logging decorator."""
        @log_performance
        async def test_function():
            await asyncio.sleep(0.01)
            return "success"

        import asyncio
        result = asyncio.run(test_function())
        assert result == "success"

    def test_structured_logging(self):
        """Test structured logging."""
        from utils.logger import StructuredLogger

        # Test with temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            logger = StructuredLogger("test_structured")

            # Should not raise an exception
            logger.log_api_call("/test", "GET", 0.5, 200)
            logger.log_agent_action("test_agent", "test_action", 1.0, True)


class TestCostTracking:
    """Test cost tracking system."""

    def test_cost_tracker_initialization(self):
        """Test cost tracker initialization."""
        tracker = CostTracker()
        assert tracker.calls == []
        assert tracker.daily_limit > 0

    def test_api_call_recording(self):
        """Test API call recording."""
        tracker = CostTracker()
        call = tracker.record_call(
            agent="test_agent",
            action="test_action",
            input_tokens=100,
            output_tokens=50
        )

        assert isinstance(call, APICall)
        assert call.agent == "test_agent"
        assert call.action == "test_action"
        assert call.input_tokens == 100
        assert call.output_tokens == 50
        assert call.cost > 0

    def test_cost_calculation(self):
        """Test cost calculation."""
        tracker = CostTracker()
        tracker.record_call("agent1", "action1", 1000, 500)  # ~$0.0105
        tracker.record_call("agent2", "action2", 2000, 1000)  # ~$0.021

        total_cost = tracker.get_total_cost()
        assert total_cost > 0.03  # Approximately $0.0315

    def test_daily_cost_tracking(self):
        """Test daily cost tracking."""
        tracker = CostTracker()
        tracker.record_call("agent", "action", 100, 50)

        daily_cost = tracker.get_daily_cost()
        assert daily_cost > 0

    def test_cost_summary(self):
        """Test cost summary generation."""
        tracker = CostTracker()
        tracker.record_call("agent1", "action1", 100, 50)
        tracker.record_call("agent2", "action2", 200, 100)

        summary = tracker.get_summary()
        assert "total_cost" in summary
        assert "total_calls" in summary
        assert "agent_costs" in summary
        assert summary["total_calls"] == 2

    def test_file_operations(self):
        """Test saving and loading cost data."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create tracker with custom data directory
            tracker = CostTracker()
            tracker.record_call("test_agent", "test_action", 100, 50)

            # Save to file
            test_file = Path(temp_dir) / "test_cost.json"
            saved_path = tracker.save_to_file(str(test_file))
            assert Path(saved_path).exists()

            # Create new tracker and load data
            new_tracker = CostTracker()
            new_tracker.load_from_file(str(test_file))

            assert len(new_tracker.calls) == len(tracker.calls)


class TestErrorHandling:
    """Test error handling utilities."""

    def test_custom_exceptions(self):
        """Test custom exception classes."""
        exc = InterviewAIException("Test message", "TEST_CODE", {"key": "value"})
        assert exc.message == "Test message"
        assert exc.error_code == "TEST_CODE"
        assert exc.details["key"] == "value"

        error_dict = exc.to_dict()
        assert error_dict["error_type"] == "InterviewAIException"
        assert error_dict["error_code"] == "TEST_CODE"

    def test_exception_decorator(self):
        """Test exception handling decorator."""
        @handle_exceptions({ValueError: LLMServiceError})
        def failing_function():
            raise ValueError("Test error")

        with pytest.raises(LLMServiceError):
            failing_function()

    def test_error_context(self):
        """Test error context manager."""
        with pytest.raises(ValueError):
            with ErrorContext("test_operation"):
                raise ValueError("Test error")

    def test_safe_execute(self):
        """Test safe execution utility."""
        def failing_function():
            raise ValueError("Test error")

        result = safe_execute(failing_function, default_value="default")
        assert result == "default"

        def successful_function():
            return "success"

        result = safe_execute(successful_function, default_value="default")
        assert result == "success"


if __name__ == "__main__":
    # Run tests if executed directly
    pytest.main([__file__, "-v"])