"""Prune optional layers, then initialise the repo. Runs with CWD = the generated repo root."""

import shutil
import subprocess
import sys
from pathlib import Path

API = Path("{{ cookiecutter.api_slug }}")
PIPELINE = "{{ cookiecutter.pipeline_name }}"
PROVIDER = "{{ cookiecutter.llm_provider }}"
DEP_MANAGER = "{{ cookiecutter.dep_manager }}"


def drop(*relative_paths: str) -> None:
    """Delete a generated file or directory that the chosen answers made irrelevant."""
    for relative in relative_paths:
        path = Path(relative)
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)


if "{{ cookiecutter.include_domain_layer }}" != "yes":
    drop(str(API / "app" / "domain"))

if "{{ cookiecutter.include_services_layer }}" != "yes":
    drop(str(API / "app" / "services"))

if "{{ cookiecutter.include_sqs }}" != "yes":
    drop(str(API / "app" / "infra" / "sqs"))

if "{{ cookiecutter.include_db }}" != "yes":
    drop(str(API / "app" / "infra" / "db"))

if "{{ cookiecutter.include_gdpr_worker }}" != "yes":
    drop(str(API / "app" / "workers" / "gdpr"))

if "{{ cookiecutter.include_eval_harness }}" != "yes":
    drop(str(API / "tests" / "eval"))

if "{{ cookiecutter.include_docker }}" != "yes":
    drop(str(API / "Dockerfile"), str(API / ".dockerignore"), str(API / "docker-compose.yml"))

if "{{ cookiecutter.include_bmad_docs }}" != "yes":
    drop("bmad-docs")

# Only the selected provider's adapter ships — an unused adapter is an untested import path.
providers_dir = API / "app" / "infra" / "llm" / "providers"
for name in ("anthropic", "openai", "ollama"):
    if name != PROVIDER:
        drop(str(providers_dir / f"{name}_provider.py"))

# pip-tools compiles .in -> .txt; uv resolves from pyproject into uv.lock. Never both.
if DEP_MANAGER == "uv":
    drop(str(API / "requirements.in"), str(API / "requirements-dev.in"))
else:
    drop(str(API / "uv.toml"))

(API / "logs").mkdir(exist_ok=True)
(API / "logs" / ".gitkeep").touch()

# .env is git-ignored; seed it from the committed example so the app runs immediately.
example = API / ".env.example"
if example.exists():
    (API / ".env").write_text(example.read_text(encoding="utf-8"), encoding="utf-8")

subprocess.run(["git", "init", "-q"], check=False)

print()
print(f"Scaffolded {Path.cwd().name}")
print(f"  cd {Path.cwd().name}/{API}")
if DEP_MANAGER == "uv":
    print("  uv sync")
else:
    print("  python -m venv .venv && .venv/Scripts/activate")
    print("  pip install pip-tools && pip-compile requirements.in && pip-compile requirements-dev.in")
    print("  pip install -r requirements.txt -r requirements-dev.txt")
print(f"  # set {PROVIDER.upper()}_API_KEY in .env, then:")
print("  python run.py")
sys.exit(0)
