from typing import List, Optional
import anthropic
from anthropic import Anthropic, APIError, APIStatusError

from .base import LLMProvider, LLMResponse, Message
from ..config import settings


class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider."""

    def __init__(self):
        self._client: Optional[Anthropic] = None
        if settings.anthropic_api_key:
            self._client = Anthropic(api_key=settings.anthropic_api_key)

    def name(self) -> str:
        return "anthropic"

    def is_available(self) -> bool:
        return settings.anthropic_api_key is not None

    def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        if not self._client:
            return LLMResponse(
                content="",
                model=settings.anthropic_model,
                provider="anthropic",
                success=False,
                error="Anthropic API key not configured"
            )

        try:
            system_message = ""
            anthropic_messages = []
            for m in messages:
                if m.role == "system":
                    system_message = m.content
                else:
                    anthropic_messages.append({"role": m.role, "content": m.content})

            response = self._client.messages.create(
                model=kwargs.get("model", settings.anthropic_model),
                system=system_message,
                messages=anthropic_messages,
                temperature=temperature,
                max_tokens=max_tokens or 4096,
            )

            return LLMResponse(
                content=response.content[0].text if response.content else "",
                model=response.model,
                provider="anthropic",
                usage=response.usage.model_dump() if response.usage else None
            )

        except (APIError, APIStatusError) as e:
            return LLMResponse(
                content="",
                model=settings.anthropic_model,
                provider="anthropic",
                success=False,
                error=str(e)
            )
