# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

Generated from `stella-agent-template`. Every module outside the shared plumbing is a stub: its
docstring states what belongs in it and which boundary it must respect. Implement them in
dependency order — schemas, then prompts, then the LLM factory, then the pipeline nodes.

## Repository layout

| Path | Contents |
|---|---|
| `{{ cookiecutter.api_slug }}/` | The service — FastAPI app, pipeline workers, infrastructure adapters |
{%- if cookiecutter.include_bmad_docs == "yes" %}
| `bmad-docs/` | Architecture, implementation plans, QA notes — the BMAD document set |
{%- endif %}

A UI, if one is added later, lands beside the API as `{{ cookiecutter.repo_slug }}-ui/`.

## Getting started

```bash
cd {{ cookiecutter.api_slug }}

python -m venv .venv
.venv\Scriptsctivate          # macOS/Linux: source .venv/bin/activate

pip install pip-tools
pip-compile requirements.in
pip-compile requirements-dev.in
pip install -r requirements.txt -r requirements-dev.txt

# set {{ cookiecutter.llm_provider|upper }}_API_KEY in .env, then:
python run.py
```

The app serves on http://localhost:8000 — `/health` and `/docs`.

## Adding or upgrading a dependency

Edit `requirements.in` (or `requirements-dev.in`), then recompile and reinstall — never
`pip install` a package without recording it:

```bash
pip-compile requirements.in
pip install -r requirements.txt
```

Commit both the `.in` and the regenerated `.txt`. The pinned `.txt` is what CI and every
teammate installs from.

## Tests

```bash
pytest                            # unit tests
pytest --run-integration          # adds integration tests (needs the local stack)
{%- if cookiecutter.include_eval_harness == "yes" %}
pytest tests/eval --run-eval      # scores the pipeline against labelled samples (calls a real LLM)
{%- endif %}
ruff check . && mypy app
```
