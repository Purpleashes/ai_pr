from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # OpenAI settings
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o"
    openai_base_url: Optional[str] = None

    # Anthropic settings
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-5-sonnet-20241022"

    # Ollama settings
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"

    # Default provider
    default_provider: str = "openai"

    # Git settings
    default_branch: str = "main"

    # Review settings
    max_diff_lines: int = 5000
    review_timeout: int = 120

    # Server settings
    host: str = "127.0.0.1"
    port: int = 8765

    model_config = {
        "env_prefix": "AI_PR_",
        "env_file": ".env",
        "extra": "ignore",
    }


settings = Settings()
