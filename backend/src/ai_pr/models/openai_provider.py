from typing import List, Optional
from openai import OpenAI, APIError, APIStatusError

from .base import LLMProvider, LLMResponse, Message
from ..config import settings


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""

    def __init__(self):
        self._client: Optional[OpenAI] = None
        if settings.openai_api_key:
            self._client = OpenAI(
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url
            )

    def name(self) -> str:
        return "openai"

    def is_available(self) -> bool:
        return settings.openai_api_key is not None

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
                model=settings.openai_model,
                provider="openai",
                success=False,
                error="OpenAI API key not configured"
            )

        try:
            openai_messages = [{"role": m.role, "content": m.content} for m in messages]
            response = self._client.chat.completions.create(
                model=kwargs.get("model", settings.openai_model),
                messages=openai_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            return LLMResponse(
                content=response.choices[0].message.content or "",
                model=response.model,
                provider="openai",
                usage=response.usage.model_dump() if response.usage else None
            )

        except (APIError, APIStatusError) as e:
            return LLMResponse(
                content="",
                model=settings.openai_model,
                provider="openai",
                success=False,
                error=str(e)
            )
