# {{ cookiecutter.api_slug }}

{{ cookiecutter.description }}

Generated from `stella-agent-template`. Only the cross-project plumbing ships as code — the
settings object, the logger, the exception hierarchy, the response envelope, the app factory, and
the health route. Every other module is yours to write.

The target structure, each layer's responsibility, and the boundaries between them are in
`../bmad-docs/architecture/project-structure.md`. Read that before adding a module.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate

pip install pip-tools
pip-compile requirements.in
pip-compile requirements-dev.in
pip install -r requirements.txt -r requirements-dev.txt

# set {{ cookiecutter.llm_provider|upper }}_API_KEY in .env, then:
python run.py
```

Serves on http://localhost:8000 — `/health` and `/docs`.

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

A fresh generation is green on all of these. Keep it that way.
{%- if cookiecutter.include_docker == "yes" %}

## Local stack

```bash
docker compose up
```

Starts this service{% if cookiecutter.include_sqs == "yes" %} plus LocalStack for SQS{% endif %}{% if cookiecutter.include_db == "yes" %} plus SQL Server{% endif %}.
{%- endif %}

## Build order

1. `app/schemas/` — the structured-output contract and any event payload shapes
2. `app/infra/prompts/` — the loader, the startup validator, and `versions/v1.0.0.yaml`
3. `app/infra/llm/` — the provider registry and the adapter for `{{ cookiecutter.llm_provider }}`
4. `app/workers/{{ cookiecutter.pipeline_name }}/` — `state.py`, then the nodes, then `graph.py` and `handler.py`
5. `app/api/{{ cookiecutter.pipeline_name }}.py` — the route, registered in `app/main.py`
{%- if cookiecutter.include_sqs == "yes" %}
6. `app/infra/sqs/` — the envelope, publisher, consumer, DLQ watcher
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
7. `app/infra/db/` — the engine and the idempotency table
{%- endif %}

## Environment

`.env` is git-ignored and seeded from `.env.example` at generation time. `app/core/config.py` is
the only place environment variables are read — nothing else calls `os.getenv()`.
{% if cookiecutter.include_business_config == "yes" %}
`config/` holds business-owned mappings only, validated at startup. Provider, model, thresholds,
and connection targets belong in `.env`, not there.
{%- else %}
This service has no `config/` directory — every value is engineering-owned and lives in `.env`.
Add `config/` only when a value is genuinely decided outside engineering; see
`../bmad-docs/architecture/project-structure.md` under Configuration.
{%- endif %}
