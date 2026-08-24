# Modified by: {{ cookiecutter.author_name }}
"""Central application configuration — the only place environment variables are read."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    # extra="ignore": .env also carries plain SDK vars (AWS_*, ...) that third-party clients read
    # straight from the environment rather than through this model.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_provider: str = "{{ cookiecutter.llm_provider }}"
    llm_model: str = "{{ cookiecutter.llm_model }}"
    llm_effort: str = "high"
{%- if cookiecutter.llm_provider == "anthropic" %}
    anthropic_api_key: str = ""
{%- elif cookiecutter.llm_provider == "openai" %}
    openai_api_key: str = ""
{%- else %}
    ollama_base_url: str = "http://localhost:11434/v1"
{%- endif %}
    prompt_version: str = "1.0.0"
    confidence_threshold: float = 0.80
{%- if cookiecutter.include_sqs == "yes" %}

    aws_region: str = "us-east-1"
    sqs_queue_url: str
    sqs_dlq_url: str
    sqs_max_receive_count: int = 5
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}

    mssql_server: str
    mssql_database: str
    mssql_driver: str = "ODBC Driver 18 for SQL Server"
    # Set when the client can't use Windows Integrated Auth (a Linux container has no Kerberos
    # ticket to present). Falls back to trusted_connection when left empty.
    mssql_user: str = ""
    mssql_password: str = ""
{%- endif %}
{%- if cookiecutter.include_services_layer == "yes" %}

    audit_service_url: str = "http://localhost:8001"
{%- endif %}


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide Settings instance, constructed once on first use."""
    return Settings()
