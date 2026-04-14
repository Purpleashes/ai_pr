#!/usr/bin/env python
"""Simple script to test API connection."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ai_pr.config import settings
from ai_pr.models import get_provider
from ai_pr.models.base import Message

print("Testing API connection...")
print(f"Provider: {settings.default_provider}")
print(f"Base URL: {settings.openai_base_url}")
print(f"Model: {settings.openai_model}")
print(f"API Key: {settings.openai_api_key[:10]}...")
print()

try:
    provider = get_provider()
    print(f"Provider: {provider.name()}")
    print(f"Available: {provider.is_available()}")
    print()

    print("Sending test message...")
    messages = [
        Message(role="system", content="You are a helpful assistant."),
        Message(role="user", content="Say hello!"),
    ]

    response = provider.chat(messages, temperature=0.7, max_tokens=100)
    print()
    print(f"Success: {response.success}")
    if response.success:
        print(f"Response: {response.content}")
    else:
        print(f"Error: {response.error}")

except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
