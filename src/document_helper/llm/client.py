"""LLM client using LiteLLM."""

import litellm

from document_helper.config import Config


class LLMClient:
    """Chat client using LiteLLM for multi-provider support."""

    def __init__(self, config: Config):
        self.config = config
        self.model = config.llm_model

    def chat(
        self,
        messages: list[dict],
        system_prompt: str | None = None,
    ) -> str:
        """Send messages and get response."""
        full_messages = []

        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})

        full_messages.extend(messages)

        response = litellm.completion(
            model=self.model,
            messages=full_messages,
        )

        return response.choices[0].message.content
