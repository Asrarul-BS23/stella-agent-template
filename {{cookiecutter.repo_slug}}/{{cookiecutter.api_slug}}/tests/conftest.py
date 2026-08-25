# Modified by: {{ cookiecutter.author_name }}
"""Shared fixtures and the env defaults that let Settings construct without a real .env."""

import os

import pytest

os.environ.setdefault("LLM_PROVIDER", "{{ cookiecutter.llm_provider }}")
os.environ.setdefault("LLM_MODEL", "{{ cookiecutter.llm_model }}")
{%- if cookiecutter.llm_provider == "anthropic" %}
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key")
{%- elif cookiecutter.llm_provider == "openai" %}
os.environ.setdefault("OPENAI_API_KEY", "test-key")
{%- else %}
os.environ.setdefault("OLLAMA_BASE_URL", "http://localhost:11434/v1")
{%- endif %}
os.environ.setdefault("PROMPT_VERSION", "1.0.0")
os.environ.setdefault("CONFIDENCE_THRESHOLD", "0.80")
{%- if cookiecutter.include_sqs == "yes" %}
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("AWS_ACCESS_KEY_ID", "test")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "test")
os.environ.setdefault("SQS_QUEUE_URL", "http://localhost:4566/000000000000/{{ cookiecutter.pipeline_name }}-queue")
os.environ.setdefault("SQS_DLQ_URL", "http://localhost:4566/000000000000/{{ cookiecutter.pipeline_name }}-queue-dlq")
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
os.environ.setdefault("MSSQL_SERVER", "localhost")
os.environ.setdefault("MSSQL_DATABASE", "{{ cookiecutter.pipeline_name }}")
{%- endif %}


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register the opt-in flags for suites that need real infrastructure or a real LLM."""
    parser.addoption("--run-integration", action="store_true", help="run integration tests")
    parser.addoption("--run-eval", action="store_true", help="run the eval harness (calls an LLM)")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip integration and eval tests unless their flag was passed."""
    for marker, flag in (("integration", "--run-integration"), ("eval", "--run-eval")):
        if not config.getoption(flag):
            skip = pytest.mark.skip(reason=f"needs {flag}")
            for item in items:
                if marker in item.keywords:
                    item.add_marker(skip)
