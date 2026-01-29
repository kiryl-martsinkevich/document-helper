"""Tests for LLM client."""

from unittest.mock import patch, MagicMock

from document_helper.llm.client import LLMClient
from document_helper.config import Config


def test_chat_sends_messages():
    """Client sends messages via LiteLLM."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    with patch("document_helper.llm.client.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="Hello!"))
        ]
        mock_litellm.completion.return_value = mock_response

        client = LLMClient(config)
        response = client.chat(
            messages=[{"role": "user", "content": "Hi"}],
            system_prompt="You are helpful.",
        )

        assert response == "Hello!"
        mock_litellm.completion.assert_called_once()


def test_chat_includes_system_prompt():
    """Client includes system prompt in messages."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    with patch("document_helper.llm.client.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="Response"))
        ]
        mock_litellm.completion.return_value = mock_response

        client = LLMClient(config)
        client.chat(
            messages=[{"role": "user", "content": "Hi"}],
            system_prompt="Be concise.",
        )

        call_args = mock_litellm.completion.call_args
        messages = call_args.kwargs["messages"]
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "Be concise."
