# Modified by: {{ cookiecutter.author_name }}
"""Ollama adapter — the only file in the app that knows how a self-hosted chat model is built."""

from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.core.config import get_settings
from app.utils.exceptions import LLMProviderConfigError


def build_chat_model() -> BaseChatModel:
    """Return the configured self-hosted chat model."""
    settings = get_settings()
    if not settings.ollama_base_url:
        raise LLMProviderConfigError("OLLAMA_BASE_URL is not set")
    return ChatOllama(model=settings.llm_model, base_url=settings.ollama_base_url)
