# Modified by: {{ cookiecutter.author_name }}
"""Smoke tests over the scaffolding itself — they pass on a freshly generated project.

Delete these as real tests arrive. One test file per `app/` module, named for the behaviour under
test, not the function name.
"""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def test_settings_load_from_the_environment() -> None:
    settings = get_settings()

    assert settings.llm_provider == "{{ cookiecutter.llm_provider }}"
    assert settings.llm_model == "{{ cookiecutter.llm_model }}"


def test_startup_config_validation_passes_and_health_reports_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"
