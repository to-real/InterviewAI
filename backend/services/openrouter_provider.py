"""
OpenRouter LLM Provider for MetaGPT
Implements BaseLLM interface to use OpenRouter API
"""
import json
import asyncio
from typing import List, Dict, Any, Optional, Union
import httpx
from metagpt.provider.base_llm import BaseLLM
from metagpt.configs.llm_config import LLMConfig


class OpenRouterLLM(BaseLLM):
    """
    OpenRouter LLM Provider
    Compatible with MetaGPT BaseLLM interface
    """

    def __init__(self, config: LLMConfig):
        """Initialize OpenRouter provider"""
        super().__init__(config)
        self.config = config
        self.api_key = config.api_key
        self.base_url = getattr(config, 'base_url', 'https://openrouter.ai/api/v1')
        self.model = getattr(config, 'model', 'anthropic/claude-sonnet-4')
        self.temperature = getattr(config, 'temperature', 0.7)
        self.max_tokens = getattr(config, 'max_token', 4096)

        # OpenRouter specific headers
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://interview-ai.com",  # Required by OpenRouter
            "X-Title": "InterviewAI"  # Required by OpenRouter
        }

        # Allow custom headers from config
        if hasattr(config, 'extra_fields') and config.extra_fields:
            custom_headers = config.extra_fields.get('headers', {})
            self.headers.update(custom_headers)

    async def _achat_completion(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Async chat completion using OpenRouter API"""
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "stream": False
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as e:
            error_msg = f"OpenRouter API error: {e.response.status_code} - {e.response.text}"
            raise Exception(error_msg)
        except Exception as e:
            raise Exception(f"OpenRouter request failed: {str(e)}")

    async def _achat_completion_stream(self, messages: List[Dict[str, Any]]) -> str:
        """Async streaming completion (not implemented for MVP)"""
        # For now, use non-streaming version
        response = await self._achat_completion(messages)
        return response["choices"][0]["message"]["content"]

    async def acompletion(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Main completion method required by BaseLLM"""
        response = await self._achat_completion(messages)

        # Convert to MetaGPT expected format
        return {
            "choices": [
                {
                    "message": {
                        "content": response["choices"][0]["message"]["content"],
                        "role": "assistant"
                    }
                }
            ],
            "usage": response.get("usage", {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            })
        }

    def get_choice_text(self, response: Dict[str, Any]) -> str:
        """Extract text from response"""
        return response["choices"][0]["message"]["content"]

    async def aask(self, messages: Union[str, List[Dict[str, Any]]], **kwargs) -> str:
        """Simple ask method for convenience"""
        if isinstance(messages, str):
            messages = [{"role": "user", "content": messages}]

        response = await self.acompletion(messages)
        return self.get_choice_text(response)

    def with_model(self, model: str) -> 'OpenRouterLLM':
        """Create new instance with different model"""
        new_config = LLMConfig(
            api_key=self.api_key,
            base_url=self.base_url,
            model=model,
            temperature=self.temperature,
            max_token=self.max_tokens
        )
        return OpenRouterLLM(new_config)


def create_openrouter_llm(
    api_key: str,
    model: str = "anthropic/claude-sonnet-4",
    base_url: str = "https://openrouter.ai/api/v1",
    temperature: float = 0.7,
    max_tokens: int = 4096,
    **kwargs
) -> OpenRouterLLM:
    """
    Factory function to create OpenRouter LLM instance

    Args:
        api_key: OpenRouter API key
        model: Model name (e.g., "anthropic/claude-sonnet-4")
        base_url: OpenRouter API base URL
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response
        **kwargs: Additional configuration

    Returns:
        OpenRouterLLM instance
    """
    config = LLMConfig(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=temperature,
        max_token=max_tokens,
        api_type="openai",  # Use openai type since OpenRouter is compatible
        **kwargs
    )

    return OpenRouterLLM(config)


# Test function
async def test_openrouter_provider():
    """Test the OpenRouter provider"""
    import os

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("WARNING: OPENROUTER_API_KEY not found")
        return False

    try:
        llm = create_openrouter_llm(api_key)

        # Test simple conversation
        response = await llm.aask("Hello! Can you briefly introduce yourself?")
        print("OpenRouter test successful!")
        print(f"Response: {response}")

        return True

    except Exception as e:
        print(f"OpenRouter test failed: {e}")
        return False


if __name__ == "__main__":
    # Quick test
    asyncio.run(test_openrouter_provider())