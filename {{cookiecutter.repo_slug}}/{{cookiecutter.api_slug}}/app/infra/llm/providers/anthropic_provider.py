# Modified by: {{ cookiecutter.author_name }}
"""Anthropic adapter — the only file in the app that knows how a Claude chat model is built."""

from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel

from app.core.config import get_settings
from app.utils.exceptions import LLMProviderConfigError

# Adaptive thinking replaces the deprecated fixed budget_tokens: on Claude Opus 5 / Sonnet 5 a
# {"type": "enabled", "budget_tokens": N} config is rejected with a 400. Depth is controlled by
# output_config.effort instead.
_THINKING = {"type": "adaptive"}


def build_chat_model() -> BaseChatModel:
    """Return the configured Claude chat model."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise LLMProviderConfigError("ANTHROPIC_API_KEY is not set")
    return ChatAnthropic(
        model_name=settings.llm_model,
        api_key=settings.anthropic_api_key,
        # Streaming keeps a large max_tokens from tripping the SDK's HTTP timeout.
        max_tokens_to_sample=16000,
        timeout=None,
        stop=None,
        thinking=_THINKING,
        model_kwargs={"output_config": {"effort": settings.llm_effort}},
    )
