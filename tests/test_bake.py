"""Bake tests for the template itself — a broken Jinja tag or hook fails here, not in a project."""

import pytest


def test_bake_with_defaults_produces_the_expected_layout(cookies):
    result = cookies.bake()

    assert result.exit_code == 0
    assert result.exception is None
    api = result.project_path / "nav-variance-commentary-api"
    assert (api / "app" / "main.py").exists()
    assert (api / "tests" / "unit" / "test_scaffolding.py").exists()
    # Every layer directory ships as an importable package, empty of modules.
    for layer in ("api", "core", "workers", "services", "infra", "schemas", "utils"):
        assert (api / "app" / layer / "__init__.py").exists(), layer
    assert (api / ".env").exists()
    # The repo root is the service, not the product folder.
    assert (api / ".gitignore").exists()
    assert (api / "README.md").exists()
    assert (api / "docker-compose.yml").exists()
    assert not (result.project_path / ".gitignore").exists()
    assert not (result.project_path / "README.md").exists()
    assert (api / ".git").is_dir()
    assert not (result.project_path / ".git").exists()
    arch = result.project_path / "bmad-docs" / "architecture"
    assert {path.name for path in arch.iterdir()} == {
        "project-structure.md",
        "tech-stack.md",
        "coding-standards-api.md",
        "coding-standards-ui.md",
    }


def test_bake_prunes_every_unselected_layer(cookies):
    result = cookies.bake(
        extra_context={
            "include_sqs": "no",
            "include_db": "no",
            "include_services_layer": "no",
            "include_eval_harness": "no",
            "include_docker": "no",
            "include_bmad_docs": "no",
        }
    )

    assert result.exit_code == 0
    api = result.project_path / "nav-variance-commentary-api"
    for pruned in ("app/infra/sqs", "app/infra/db", "app/services", "tests/eval"):
        assert not (api / pruned).exists(), pruned
    assert not (api / "Dockerfile").exists()
    assert not (result.project_path / "bmad-docs").exists()


def test_bake_ships_no_implementation_modules(cookies):
    """Layer directories carry a README and a package marker — never a stubbed module."""
    result = cookies.bake()

    app_dir = result.project_path / "nav-variance-commentary-api" / "app"
    shipped = {path.name for path in app_dir.rglob("*.py")}
    # Only the cross-project plumbing ships as code; everything else is the project's to write.
    assert shipped == {
        "__init__.py",
        "main.py",
        "health.py",
        "config.py",
        "response.py",
        "logging.py",
        "exceptions.py",
    }
    for path in app_dir.rglob("*.py"):
        assert "NotImplementedError" not in path.read_text(encoding="utf-8"), path


def test_bake_accepts_a_non_anthropic_provider(cookies):
    result = cookies.bake(extra_context={"llm_provider": "openai", "llm_model": "gpt-4o"})

    assert result.exit_code == 0
    api = result.project_path / "nav-variance-commentary-api"
    assert "OPENAI_API_KEY" in (api / ".env.example").read_text(encoding="utf-8")
    assert "langchain-openai" in (api / "requirements.in").read_text(encoding="utf-8")


@pytest.mark.parametrize("bad_model", ["claude-haiku-4.5", "claude-sonnet-4-5-20250929"])
def test_bake_rejects_an_invalid_anthropic_model_id(cookies, bad_model):
    result = cookies.bake(extra_context={"llm_model": bad_model})

    assert result.exit_code != 0


def test_bake_rejects_an_api_slug_that_does_not_end_in_api(cookies):
    result = cookies.bake(extra_context={"api_slug": "nav-variance-commentary-service"})

    assert result.exit_code != 0


def test_bake_omits_business_config_by_default(cookies):
    """Most agents have nothing a non-engineer owns, so config/ is opt-in."""
    result = cookies.bake()

    api = result.project_path / "nav-variance-commentary-api"
    assert not (api / "config").exists()
    # Its loader goes with it — there would be nothing left to load.
    assert not (api / "app" / "core" / "yaml_config.py").exists()
    main = (api / "app" / "main.py").read_text(encoding="utf-8")
    assert "yaml_config" not in main
    assert "require_keys" not in main
    assert "COPY config" not in (api / "Dockerfile").read_text(encoding="utf-8")


def test_bake_with_business_config_wires_it_end_to_end(cookies):
    """config/ holds business-owned mappings only — an llm.yaml there drifts against .env."""
    result = cookies.bake(extra_context={"include_business_config": "yes"})

    assert result.exit_code == 0
    api = result.project_path / "nav-variance-commentary-api"
    assert (api / "config" / "routing_map.yaml").exists()
    assert not (api / "config" / "llm.yaml").exists()
    assert (api / "app" / "core" / "yaml_config.py").exists()
    assert 'require_keys("routing_map", "classes")' in (
        api / "app" / "main.py"
    ).read_text(encoding="utf-8")
    assert "COPY config" in (api / "Dockerfile").read_text(encoding="utf-8")


def test_bake_ships_one_dependency_workflow_only(cookies):
    """pip-tools is the team's only workflow — no uv artefacts, no duplicated dep lists."""
    result = cookies.bake()

    api = result.project_path / "nav-variance-commentary-api"
    assert (api / "requirements.in").exists()
    assert (api / "requirements-dev.in").exists()
    assert not (api / "uv.toml").exists()
    assert not (api / "uv.lock").exists()
    # Deps live in requirements.in only — a second copy in pyproject.toml would drift.
    assert "dependencies = [" not in (api / "pyproject.toml").read_text(encoding="utf-8")
    dockerfile = (api / "Dockerfile").read_text(encoding="utf-8")
    assert "uv sync" not in dockerfile
    assert "pip install --no-cache-dir -r requirements.txt" in dockerfile


def test_bake_never_ships_a_gdpr_worker(cookies):
    """The GDPR cascade is project-specific; it is not part of the scaffolding."""
    result = cookies.bake()

    assert not (result.project_path / "nav-variance-commentary-api" / "app" / "workers" / "gdpr").exists()


def test_bake_ships_no_per_directory_readmes_under_app(cookies):
    """project-structure.md is the single authoritative structure document."""
    result = cookies.bake()

    app_dir = result.project_path / "nav-variance-commentary-api" / "app"
    assert list(app_dir.rglob("README.md")) == []
