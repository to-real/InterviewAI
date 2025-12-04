#!/usr/bin/env python3
"""
Test OpenRouter integration with MetaGPT
"""
import asyncio
import os
from metagpt.configs.llm_config import LLMConfig
from metagpt.provider.openai_api import OpenAILLM

async def test_openrouter_integration():
    """Test if we can use OpenRouter with MetaGPT's OpenAI provider"""

    # Configure for OpenRouter
    config = LLMConfig(
        api_type="openai",  # Use OpenAI type for OpenRouter compatibility
        base_url="https://openrouter.ai/api/v1",  # OpenRouter endpoint
        api_key="sk-or-v1-YOUR_API_KEY_HERE",  # Replace with actual OpenRouter key
        model="anthropic/claude-sonnet-4",  # OpenRouter model format
        temperature=0.7,
        max_token=1000
    )

    # Create LLM instance
    llm = OpenAILLM(config)

    # Test basic completion
    try:
        print("Testing OpenRouter integration...")

        # Simple test message
        messages = [{"role": "user", "content": "Hello! Can you tell me a brief joke about programming?"}]

        response = await llm.aask(messages)
        print("Success! OpenRouter response:")
        print(f"Response: {response}")

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

async def test_with_actual_key():
    """Test with actual OpenRouter API key from environment"""

    # Get API key from environment
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("WARNING: OPENROUTER_API_KEY not found in environment")
        print("Please set your OpenRouter API key:")
        print("export OPENROUTER_API_KEY='sk-or-v1-your-key-here'")
        return False

    # Configure for OpenRouter
    config = LLMConfig(
        api_type="openai",
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        model="anthropic/claude-sonnet-4",
        temperature=0.7,
        max_token=1000,
        # OpenRouter specific headers can be added via extra_fields
        extra_fields={
            "headers": {
                "HTTP-Referer": "https://interview-ai.com",
                "X-Title": "InterviewAI"
            }
        }
    )

    # Create LLM instance
    llm = OpenAILLM(config)

    try:
        print("Testing OpenRouter with actual API key...")

        # Test messages
        messages = [{"role": "user", "content": "You are helping test an AI interview system. Respond briefly confirming you can understand this message."}]

        response = await llm.aask(messages)
        print("OpenRouter integration successful!")
        print(f"Response: {response}")

        return True

    except Exception as e:
        print(f"Error with OpenRouter: {e}")
        return False

if __name__ == "__main__":
    print("Testing OpenRouter + MetaGPT Integration")
    print("=" * 50)

    # Test 1: Configuration test (without real API call)
    print("\n1. Testing configuration...")
    asyncio.run(test_openrouter_integration())

    # Test 2: Actual API call (if key available)
    print("\n2. Testing with actual API key...")
    asyncio.run(test_with_actual_key())

    print("\nTest complete!")