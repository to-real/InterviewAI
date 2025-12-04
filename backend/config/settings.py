"""
InterviewAI Configuration Management
Centralized configuration using Pydantic settings for type safety and validation.
"""

from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # OpenRouter API Configuration
    openrouter_api_key: str = Field(..., description="OpenRouter API key")

    # MetaGPT Configuration
    metagpt_model_type: str = Field(default="openai", description="MetaGPT model type")
    metagpt_model_name: str = Field(default="anthropic/claude-sonnet-4", description="MetaGPT model name")

    # FastAPI Server Configuration
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8000, description="API server port")
    cors_origins: str = Field(default="http://localhost:3000", description="CORS allowed origins")

    # Development Configuration
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")

    # Cost Control
    daily_cost_limit: float = Field(default=10.0, description="Daily cost limit in USD")

    # File Paths
    log_dir: str = Field(default="logs", description="Log directory")
    data_dir: str = Field(default="data", description="Data directory")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._validate_config()
        self._ensure_directories()

    def _validate_config(self) -> None:
        """Validate required configuration."""
        required_fields = ["openrouter_api_key"]
        missing_fields = []

        for field in required_fields:
            if not getattr(self, field):
                missing_fields.append(field)

        if missing_fields:
            raise ValueError(f"Missing required configuration: {missing_fields}")

    def _ensure_directories(self) -> None:
        """Ensure required directories exist."""
        directories = [self.log_dir, self.data_dir]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance."""
    return settings