#!/usr/bin/env python3
"""
Simple debug test for OpenRouter API
"""
import asyncio
import os
import httpx


async def test_openrouter_direct():
    """Test OpenRouter with direct HTTP call"""
    print("=== OpenRouter Direct API Test ===")

    api_key = os.getenv("OPENROUTER_API_KEY")
    print(f"API Key exists: {bool(api_key)}")

    if not api_key:
        print("ERROR: No API key found!")
        return False

    print(f"API Key length: {len(api_key)}")
    print(f"API Key prefix: {api_key[:10]}")

    if "your-key-here" in api_key.lower():
        print("WARNING: This looks like a test key!")
        return False

    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://interview-ai.com",
            "X-Title": "InterviewAI Debug"
        }

        payload = {
            "model": "anthropic/claude-sonnet-4",
            "messages": [{"role": "user", "content": "Reply exactly: REAL_CLAUDE_TEST"}],
            "max_tokens": 20
        }

        print("Making HTTP request to OpenRouter...")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )

            print(f"Status code: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                print(f"Response: {content}")
                print(f"Model used: {data.get('model', 'N/A')}")

                if "REAL_CLAUDE_TEST" in content:
                    print("SUCCESS: This is real Claude!")
                    return True
                else:
                    print("WARNING: Unexpected response!")
                    return False
            else:
                print(f"ERROR: {response.text}")
                return False

    except Exception as e:
        print(f"ERROR: {e}")
        return False


async def main():
    success = await test_openrouter_direct()
    print(f"\nResult: {'SUCCESS - Real Claude API' if success else 'FAILED - Not real API'}")
    return success


if __name__ == "__main__":
    asyncio.run(main())