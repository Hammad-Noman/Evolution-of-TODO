"""Application configuration using pydantic-settings.

Loads configuration from environment variables with validation.
Reference: Phase II spec.md, ADR-003 (HTTP-Only cookies).
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str

    # JWT Configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    # OpenAI Configuration
    # Task: T-006 (LLM Proxy Service)
    OPENAI_API_KEY: str = "placeholder"
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_FALLBACK_MODEL: str = "gpt-4o-mini"
    OPENAI_RETRY_ATTEMPTS: int = 3
    OPENAI_MAX_TOKENS: int = 1000

    # Agent Guidelines
    MAX_CLARIFICATION_TURNS: int = 2

    # Environment
    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


# Global settings instance
settings = Settings()
