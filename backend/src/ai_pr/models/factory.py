from typing import Dict, Type, Optional
from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .ollama_provider import OllamaProvider
from ..config import settings


_providers: Dict[str, Type[LLMProvider]] = {}
_instances: Dict[str, LLMProvider] = {}


def register_provider(name: str, provider_class: Type[LLMProvider]):
    """Register a new provider type."""
    _providers[name.lower()] = provider_class


def get_provider(name: Optional[str] = None) -> LLMProvider:
    """Get an LLM provider instance.

    Args:
        name: Provider name (openai, anthropic, ollama). If None, uses default.

    Returns:
        LLMProvider instance
    """
    provider_name = (name or settings.default_provider).lower()

    if provider_name not in _instances:
        if provider_name not in _providers:
            raise ValueError(f"Unknown provider: {provider_name}. Available: {list(_providers.keys())}")
        _instances[provider_name] = _providers[provider_name]()

    return _instances[provider_name]


# Register built-in providers
register_provider("openai", OpenAIProvider)
register_provider("anthropic", AnthropicProvider)
register_provider("ollama", OllamaProvider)
