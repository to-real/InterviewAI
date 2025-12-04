"""
Quick setup test to verify InterviewAI infrastructure is working.
"""

import os
import sys
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def test_basic_imports():
    """Test that all basic modules can be imported."""
    try:
        print("Testing basic imports...")

        # Test configuration
        from config.settings import Settings
        print("Configuration module imported successfully")

        # Test logging
        from utils.logger import setup_logger
        print("Logging module imported successfully")

        # Test cost tracking
        from utils.cost_tracker import CostTracker
        print("Cost tracking module imported successfully")

        # Test error handling
        from utils.error_handler import handle_exceptions
        print("Error handling module imported successfully")

        # Test exceptions
        from exceptions.custom_exceptions import InterviewAIException
        print("Custom exceptions module imported successfully")

        return True

    except ImportError as e:
        print(f"Import error: {e}")
        return False

def test_configuration():
    """Test configuration with environment variables."""
    try:
        print("\nTesting configuration...")

        # Set test environment variables
        os.environ['ANTHROPIC_API_KEY'] = 'test-key-for-setup'
        os.environ['DEBUG'] = 'true'

        from config.settings import settings

        print(f"✅ Settings loaded successfully")
        print(f"   - API Host: {settings.api_host}")
        print(f"   - API Port: {settings.api_port}")
        print(f"   - Debug Mode: {settings.debug}")
        print(f"   - Log Level: {settings.log_level}")

        return True

    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_logging():
    """Test logging system."""
    try:
        print("\nTesting logging system...")

        from utils.logger import setup_logger

        logger = setup_logger("setup_test")
        logger.info("This is a test log message")
        logger.warning("This is a test warning")
        logger.error("This is a test error")

        print("✅ Logging system working correctly")
        return True

    except Exception as e:
        print(f"❌ Logging test failed: {e}")
        return False

def test_cost_tracking():
    """Test cost tracking system."""
    try:
        print("\nTesting cost tracking...")

        from utils.cost_tracker import cost_tracker

        # Record a test call
        call = cost_tracker.record_call(
            agent="test_agent",
            action="setup_test",
            input_tokens=10,
            output_tokens=5
        )

        print(f"✅ Cost tracking working correctly")
        print(f"   - Recorded call cost: ${call.cost:.6f}")

        # Get summary
        summary = cost_tracker.get_summary()
        print(f"   - Total calls: {summary['total_calls']}")
        print(f"   - Total cost: ${summary['total_cost']:.6f}")

        return True

    except Exception as e:
        print(f"❌ Cost tracking test failed: {e}")
        return False

def test_error_handling():
    """Test error handling system."""
    try:
        print("\nTesting error handling...")

        from exceptions.custom_exceptions import InterviewAIException
        from utils.error_handler import safe_execute

        # Test custom exception
        try:
            raise InterviewAIException("Test exception", "TEST_CODE")
        except InterviewAIException as e:
            print(f"✅ Custom exception working: {e.error_code}")

        # Test safe execution
        def failing_func():
            raise ValueError("Test error")

        result = safe_execute(failing_func, default_value="safe")
        print(f"✅ Safe execution working: {result}")

        return True

    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False

def main():
    """Run all setup tests."""
    print("InterviewAI Infrastructure Setup Test")
    print("=" * 50)

    tests = [
        ("Basic Imports", test_basic_imports),
        ("Configuration", test_configuration),
        ("Logging", test_logging),
        ("Cost Tracking", test_cost_tracking),
        ("Error Handling", test_error_handling),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        if test_func():
            passed += 1
        print()

    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All infrastructure tests passed!")
        print("✅ InterviewAI backend is ready for development!")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)