"""Configuration loading from environment variables."""

from dataclasses import dataclass
from os import environ

from dotenv import load_dotenv


@dataclass
class Config:
    """Application configuration."""

    llm_model: str
    embed_model: str
    openai_api_key: str | None
    anthropic_api_key: str | None

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        load_dotenv()

        return cls(
            llm_model=environ.get("LLM_MODEL", "gpt-4o"),
            embed_model=environ.get("EMBED_MODEL", "text-embedding-3-small"),
            openai_api_key=environ.get("OPENAI_API_KEY"),
            anthropic_api_key=environ.get("ANTHROPIC_API_KEY"),
        )
