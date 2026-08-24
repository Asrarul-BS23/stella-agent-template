# Project Structure

```
{{ cookiecutter.api_slug }}/
│
├── app/
│   ├── main.py               App factory — startup config validation, routes, consumer lifespan
│   ├── api/                  HTTP routes only. No business logic.
│   ├── core/                 Config layer — settings + business-owned YAML loading
{%- if cookiecutter.include_domain_layer == "yes" %}
│   ├── domain/               Deterministic business rules. Zero LLM dependency.
{%- endif %}
│   ├── workers/              Pipeline orchestration — the business logic lives here
│   │   ├── {{ cookiecutter.pipeline_name }}/
│   │   │   ├── graph.py       The only place graph wiring exists
│   │   │   ├── handler.py     Entry point — builds initial state, runs the graph
│   │   │   ├── state.py       The single TypedDict threaded through every node
│   │   │   └── nodes/         One file per pipeline step
{%- if cookiecutter.include_gdpr_worker == "yes" %}
│   │   └── gdpr/              Erasure-event consumer, cascades deletes to derived records
{%- endif %}
{%- if cookiecutter.include_services_layer == "yes" %}
│   ├── services/             Thin clients for internal/external systems
{%- endif %}
│   ├── infra/                Infrastructure-level concerns
│   │   ├── llm/              Provider factory + one adapter per provider
│   │   ├── prompts/          Versioned prompt loading + startup validation
{%- if cookiecutter.include_sqs == "yes" %}
│   │   ├── sqs/              Publish/consume, DLQ watch, queue bootstrap
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
│   │   └── db/               Persistence access — one module per table/concern
{%- endif %}
│   ├── schemas/              Shared Pydantic contracts — the only shapes crossing layers
│   └── utils/                Logging, exceptions. No dependency on any other layer.
│
├── config/                   Business-owned static config, validated on startup
{%- if cookiecutter.include_docker == "yes" %}
├── Dockerfile
├── docker-compose.yml        Local stack
{%- endif %}
├── tests/
│   ├── unit/                 Mocks all external I/O
│   ├── integration/          Runs against local infrastructure
{%- if cookiecutter.include_eval_harness == "yes" %}
│   └── eval/                 Labelled sample set + scoring harness
{%- endif %}
├── .env.example
├── requirements.in / .txt          Runtime deps — .in is edited, .txt is compiled
├── requirements-dev.in / .txt      Dev deps, constrained by requirements.txt
├── pyproject.toml                  Tooling config (ruff, mypy, pytest)
└── run.py
```

## Layer mapping

| Layer | Folder | Responsibility |
|---|---|---|
| API | `app/api/` | HTTP routes only — no business logic |
| Config | `app/core/` | The single entry point for env vars and business-owned YAML |
{%- if cookiecutter.include_domain_layer == "yes" %}
| Domain | `app/domain/` | Deterministic rules, callable and testable with no LLM present |
{%- endif %}
| Worker | `app/workers/` | The pipeline itself — graph wiring and one node per step |
{%- if cookiecutter.include_services_layer == "yes" %}
| Service | `app/services/` | Clients for other systems — one module per system |
{%- endif %}
| Infrastructure | `app/infra/` | LLM providers, prompt versions{% if cookiecutter.include_sqs == "yes" %}, queue{% endif %}{% if cookiecutter.include_db == "yes" %}, database{% endif %} |
| Schema | `app/schemas/` | Shared Pydantic models — the contracts every layer agrees on |
| Utility | `app/utils/` | Logging and exceptions, with no dependency on any other layer |

## Module boundaries

- **Data flow is unidirectional** — each layer calls only the layer below it, never above.
{%- if cookiecutter.include_domain_layer == "yes" %}
- **`app/domain/` never imports `app/infra/llm/`.** Deterministic logic must be testable with no
  LLM dependency. `app/workers/` is the only place that sequences domain work into an LLM call.
{%- endif %}
- **Graph wiring lives in exactly one file.** Nodes never call each other directly. A new step is
  a new node plus an edge, not a second responsibility bolted onto an existing node.
- **`app/schemas/` has no logic** — only Pydantic models, so a shape change is one edit.
- **No raw `dict` crosses a layer boundary**, whether it is an event payload, an LLM structured
  output, or a service-client call.
- **Output validation runs as plain code, not a second LLM call.** It rejects any model output
  carrying a number, date, or amount absent from the input.
{%- if cookiecutter.include_sqs == "yes" %}
- **A queue message is deleted only after its handler commits.** A crash in between means
  redelivery, so the whole pipeline must be safe to run twice on the same `event_id`.
{%- endif %}
- **Nothing auto-executes.** The LLM proposes structured output; an operator confirms before any
  outbound action, write-back, or send.
