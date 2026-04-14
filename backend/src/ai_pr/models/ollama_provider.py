from typing import List, Optional
import httpx

from .base import LLMProvider, LLMResponse, Message
from ..config import settings


class OllamaProvider(LLMProvider):
    """Ollama local model provider."""

    def __init__(self):
        self._client = httpx.Client(timeout=120.0)

    def name(self) -> str:
        return "ollama"

    def is_available(self) -> bool:
        try:
            response = self._client.get(f"{settings.ollama_base_url}/api/tags", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False

    def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        try:
            ollama_messages = [{"role": m.role, "content": m.content} for m in messages]

            payload = {
                "model": kwargs.get("model", settings.ollama_model),
                "messages": ollama_messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                }
            }
            if max_tokens:
                payload["options"]["num_predict"] = max_tokens

            response = self._client.post(
                f"{settings.ollama_base_url}/api/chat",
                json=payload,
                timeout=settings.review_timeout
            )
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data.get("message", {}).get("content", ""),
                model=data.get("model", settings.ollama_model),
                provider="ollama",
                usage=data.get("usage")
            )

        except httpx.HTTPError as e:
            return LLMResponse(
                content="",
                model=settings.ollama_model,
                provider="ollama",
                success=False,
                error=f"HTTP error: {str(e)}"
            )
        except Exception as e:
            return LLMResponse(
                content="",
                model=settings.ollama_model,
                provider="ollama",
                success=False,
                error=str(e)
            )
