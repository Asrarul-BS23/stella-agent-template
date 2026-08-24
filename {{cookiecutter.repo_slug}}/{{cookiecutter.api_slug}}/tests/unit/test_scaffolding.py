# Modified by: {{ cookiecutter.author_name }}
"""Smoke tests over the scaffolding itself — they pass on a freshly generated project.

Replace these with real behaviour tests as each layer is implemented. One test file per app/
module, named after the behaviour under test.
"""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.workers.{{ cookiecutter.pipeline_name }}.graph import get_{{ cookiecutter.pipeline_name }}_graph
from app.workers.{{ cookiecutter.pipeline_name }}.handler import initial_state


def test_settings_load_from_the_environment() -> None:
    settings = get_settings()

    assert settings.llm_provider == "{{ cookiecutter.llm_provider }}"
    assert settings.llm_model == "{{ cookiecutter.llm_model }}"


def test_startup_config_validation_passes_and_health_reports_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_the_pipeline_graph_compiles() -> None:
    assert get_{{ cookiecutter.pipeline_name }}_graph() is not None


def test_initial_state_sets_every_field_exactly_once() -> None:
    state = initial_state("subject-1", "some source text")

    assert state["subject_id"] == "subject-1"
    assert state["extraction"] is None
    assert state["validation_errors"] == []
    assert state["requires_human_review"] is False
