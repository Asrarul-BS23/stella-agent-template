# Modified by: {{ cookiecutter.author_name }}
"""Every custom exception in the app — one module, so no layer invents its own hierarchy.

Add a named exception per failure a caller needs to tell apart. A failure that is expected to
happen sometimes deserves its own type, not a generic one.
"""


class ConfigError(Exception):
    """Base class for configuration failures that must abort startup."""


class YamlConfigNotFoundError(ConfigError):
    """Raised when a required config/<name>.yaml file does not exist."""


class InvalidYamlConfigError(ConfigError):
    """Raised when a config YAML file is malformed or missing a required key."""


class UnknownLLMProviderError(ConfigError):
    """Raised when a configured LLM provider name has no registered adapter."""


class LLMProviderConfigError(ConfigError):
    """Raised when an LLM provider adapter is missing a required setting (e.g. an API key)."""


class PromptVersionNotFoundError(ConfigError):
    """Raised when the active prompt version's YAML file does not exist."""


class InvalidPromptTemplateError(ConfigError):
    """Raised when a prompt version file is malformed or missing a required key."""


class LLMInvocationError(Exception):
    """Raised when every provider attempt for a single LLM call has failed."""


class ValidationRejectedError(Exception):
    """Raised when deterministic post-LLM validation rejects the model's output."""
{%- if cookiecutter.include_sqs == "yes" %}


class EventPublishError(Exception):
    """Raised when publishing an event envelope to the queue fails."""


class EventConsumeError(Exception):
    """Raised when a consumer handler fails to process a message."""
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}


class StoreError(Exception):
    """Raised when a database read or write fails."""


class IdempotencyCheckError(StoreError):
    """Raised when the idempotency dedup check or write fails."""
{%- endif %}
{%- if cookiecutter.include_services_layer == "yes" %}


class AuditClientError(Exception):
    """Raised when an Audit Service call fails or returns a non-2xx response."""
{%- endif %}
