# Modified by: {{ cookiecutter.author_name }}
"""OpenAI adapter — the only file that knows how an OpenAI chat model is constructed."""

from langchain_core.language_models import BaseChatModel

from app.core.config import get_settings
from app.utils.exceptions import LLMProviderConfigError


def build_chat_model() -> BaseChatModel:
    """Return the configured OpenAI chat model."""
    settings = get_settings()
    if not settings.openai_api_key:
        raise LLMProviderConfigError("OPENAI_API_KEY is not set")
    raise NotImplementedError
