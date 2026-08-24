# Modified by: {{ cookiecutter.author_name }}
"""LLM provider factory — resolves a provider name to a chat model, and invokes it.

Adding a provider is one adapter file plus one registry entry. No pipeline code changes.
"""

from collections.abc import Callable, Sequence
from typing import TypeVar

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from pydantic import BaseModel

from app.infra.llm.providers import {{ cookiecutter.llm_provider }}_provider
from app.utils.exceptions import UnknownLLMProviderError

_REGISTRY: dict[str, Callable[[], BaseChatModel]] = {
    "{{ cookiecutter.llm_provider }}": {{ cookiecutter.llm_provider }}_provider.build_chat_model,
}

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
    """Call the active provider for a schema-constrained result.

    Implement here: resolve the active provider from settings, bind the schema with
    `with_structured_output`, and apply this project's retry-then-fail policy. A deterministic
    misconfiguration must raise immediately rather than consume retries.
    """
    raise NotImplementedError
