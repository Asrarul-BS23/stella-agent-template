# Modified by: {{ cookiecutter.author_name }}
"""OpenAI adapter — the only file in the app that knows how an OpenAI chat model is built."""

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.utils.exceptions import LLMProviderConfigError


def build_chat_model() -> BaseChatModel:
    """Return the configured OpenAI chat model."""
    settings = get_settings()
    if not settings.openai_api_key:
        raise LLMProviderConfigError("OPENAI_API_KEY is not set")
    return ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key)
