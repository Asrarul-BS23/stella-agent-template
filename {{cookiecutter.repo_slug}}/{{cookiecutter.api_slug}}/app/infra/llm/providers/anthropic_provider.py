# Modified by: {{ cookiecutter.author_name }}
"""Anthropic adapter — the only file that knows how a Claude chat model is constructed.

Set depth of reasoning with `effort`, never a fixed thinking-token budget: current Claude models
reject `budget_tokens` with a 400. Use `thinking={"type": "adaptive"}`.
"""

from langchain_core.language_models import BaseChatModel

from app.core.config import get_settings
from app.utils.exceptions import LLMProviderConfigError


def build_chat_model() -> BaseChatModel:
    """Return the configured Claude chat model."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise LLMProviderConfigError("ANTHROPIC_API_KEY is not set")
    raise NotImplementedError
