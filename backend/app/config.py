"""
Omni-Bridge AI — Configuration
Loads settings from environment variables with sensible defaults.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Groq LLM
    groq_api_key: Optional[str] = None
    groq_model: str = "llama-3.3-70b-versatile"

    # Confidence threshold — below this, mappings are flagged for human review
    confidence_threshold: float = 0.85

    # Mock API base URL
    mock_api_url: str = "http://localhost:3001"

    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    @property
    def llm_available(self) -> bool:
        """Check if an LLM API key is configured."""
        return bool(self.groq_api_key and self.groq_api_key != "your_groq_api_key_here")

    model_config = {"env_file": ".env", "extra": "ignore"}


# Singleton settings instance
settings = Settings()
