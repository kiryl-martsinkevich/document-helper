"""Tests for configuration loading."""

import os
from document_helper.config import Config


def test_config_loads_from_env(monkeypatch):
    """Config loads LLM and embedding settings from environment."""
    monkeypatch.setenv("LLM_MODEL", "gpt-4o")
    monkeypatch.setenv("EMBED_MODEL", "text-embedding-3-small")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    config = Config.from_env()

    assert config.llm_model == "gpt-4o"
    assert config.embed_model == "text-embedding-3-small"
    assert config.openai_api_key == "sk-test"


def test_config_defaults(monkeypatch):
    """Config uses defaults when env vars missing."""
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("EMBED_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    config = Config.from_env()

    assert config.llm_model == "gpt-4o"
    assert config.embed_model == "text-embedding-3-small"
