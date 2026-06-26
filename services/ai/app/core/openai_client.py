import os
import httpx
from typing import Any, Dict
from app.core.config import settings

# OpenAI API configuration
OPENAI_API_KEY = settings.OPENAI_API_KEY
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-3.5-turbo"

def get_chat_completion(prompt: str, model: str = DEFAULT_MODEL) -> Dict[str, Any]:
    """Call OpenAI Chat Completion API.

    Args:
        prompt: User prompt string.
        model: Model name (defaults to gpt-3.5-turbo).
    Returns:
        The JSON response from OpenAI.
    """
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
    }
    response = httpx.post(OPENAI_API_URL, headers=headers, json=payload, timeout=30.0)
    response.raise_for_status()
    return response.json()

def extract_content(response: Dict[str, Any]) -> str:
    """Extract the assistant message content from the OpenAI response."""
    choices = response.get("choices", [])
    if not choices:
        return ""
    return choices[0].get("message", {}).get("content", "")
