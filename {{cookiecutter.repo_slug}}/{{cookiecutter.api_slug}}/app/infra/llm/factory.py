# Modified by: {{ cookiecutter.author_name }}
"""LLM provider factory + retrying structured-output invocation.

Adding a provider is one adapter file plus one registry entry — no pipeline code changes.
"""

import asyncio
from collections.abc import Callable, Sequence
from typing import TypeVar, cast

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from pydantic import BaseModel

from app.core.config import get_settings
from app.infra.llm.providers import {{ cookiecutter.llm_provider }}_provider
from app.utils.exceptions import (
    LLMInvocationError,
    LLMProviderConfigError,
    UnknownLLMProviderError,
)
from app.utils.logging import get_logger

logger = get_logger(__name__)

_REGISTRY: dict[str, Callable[[], BaseChatModel]] = {
    "{{ cookiecutter.llm_provider }}": {{ cookiecutter.llm_provider }}_provider.build_chat_model,
}

_MAX_ATTEMPTS = 3
_BACKOFF_BASE_SECONDS = 1.0
# A deterministic misconfiguration will never self-resolve by waiting — don't burn retries on it.
_NON_TRANSIENT_ERRORS = (LLMProviderConfigError, UnknownLLMProviderError)

SchemaT = TypeVar("SchemaT", bound=BaseModel)


def get_chat_model(provider: str) -> BaseChatModel:
    """Resolve a provider name to its configured LangChain chat model."""
    builder = _REGISTRY.get(provider)
    if builder is None:
        raise UnknownLLMProviderError(f"Unknown LLM provider: {provider}")
    return builder()


async def invoke_structured(
    schema: type[SchemaT], messages: Sequence[BaseMessage], *, provider: str | None = None
) -> SchemaT:
    """Call the active provider for a schema-constrained result, retrying transient failures."""
    active = provider or get_settings().llm_provider
    last_exc: Exception = LLMInvocationError(f"{active} never attempted")

    for attempt in range(1, _MAX_ATTEMPTS + 1):
        try:
            model = get_chat_model(active).with_structured_output(schema)
            result = await model.ainvoke(messages)
            logger.info(
                "LLM invocation succeeded", extra={"provider": active, "attempt": attempt}
            )
            return cast(SchemaT, result)
        except _NON_TRANSIENT_ERRORS as exc:
            logger.error(
                "LLM misconfigured — skipping remaining attempts",
                extra={"provider": active, "error": str(exc)},
            )
            raise
        except Exception as exc:
            last_exc = exc
            logger.warning(
                "LLM attempt failed",
                extra={"provider": active, "attempt": attempt, "error": str(exc)},
            )
            if attempt < _MAX_ATTEMPTS:
                await asyncio.sleep(_BACKOFF_BASE_SECONDS * (2 ** (attempt - 1)))

    raise LLMInvocationError(f"All {_MAX_ATTEMPTS} attempts against {active} failed") from last_exc
