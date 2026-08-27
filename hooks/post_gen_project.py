"""Prune optional layers, then initialise the repo. Runs with CWD = the generated repo root."""

import shutil
import subprocess
import sys
from pathlib import Path

API = Path("{{ cookiecutter.api_slug }}")
PIPELINE = "{{ cookiecutter.pipeline_name }}"
PROVIDER = "{{ cookiecutter.llm_provider }}"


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

# config/ earns its place only when a non-engineer genuinely owns some of these values.
# Without it there is nothing to load, so its loader goes too.
if "{{ cookiecutter.include_business_config }}" != "yes":
    drop(str(API / "config"), str(API / "app" / "core" / "yaml_config.py"))

if "{{ cookiecutter.include_sqs }}" != "yes":
    drop(str(API / "app" / "infra" / "sqs"))

if "{{ cookiecutter.include_db }}" != "yes":
    drop(str(API / "app" / "infra" / "db"))

if "{{ cookiecutter.include_eval_harness }}" != "yes":
    drop(str(API / "tests" / "eval"))

if "{{ cookiecutter.include_docker }}" != "yes":
    drop(str(API / "Dockerfile"), str(API / ".dockerignore"), str(API / "docker-compose.yml"))

if "{{ cookiecutter.include_bmad_docs }}" != "yes":
    drop("bmad-docs")

(API / "logs").mkdir(exist_ok=True)
(API / "logs" / ".gitkeep").touch()

# .env is git-ignored; seed it from the committed example so the app runs immediately.
example = API / ".env.example"
if example.exists():
    (API / ".env").write_text(example.read_text(encoding="utf-8"), encoding="utf-8")

subprocess.run(["git", "init", "-q"], cwd=API, check=False)

print()
print(f"Scaffolded {Path.cwd().name} (product folder - not a repo)")
print(f"  cd {Path.cwd().name}/{API}          # the git repo lives here")
print("  python -m venv .venv")
print(r"  .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate")
print("  pip install pip-tools")
print("  pip-compile requirements.in && pip-compile requirements-dev.in")
print("  pip install -r requirements.txt -r requirements-dev.txt")
print(f"  # set {PROVIDER.upper()}_API_KEY in .env, then:")
print("  python run.py")
sys.exit(0)
