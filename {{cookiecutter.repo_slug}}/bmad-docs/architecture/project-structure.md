# {{ cookiecutter.project_name }} — Project Structure

Where code for each concern lives, what each layer owns, and the boundaries that must hold.
This is the authoritative structure document — there are no per-directory READMEs to consult.

The product is two independent repositories under one product folder. The product folder itself
is not a repository.

```
{{ cookiecutter.repo_slug }}/           <- product folder, NOT a repo
├── bmad-docs/                          <- these documents
├── {{ cookiecutter.api_slug }}/        <- repo
└── {{ cookiecutter.repo_slug }}-ui/    <- repo
```

| Path | Is it a repo? | Holds |
|---|---|---|
| `{{ cookiecutter.repo_slug }}/` | No | Nothing of its own — just a folder grouping the three below |
| `bmad-docs/` | No | These architecture documents, governing both services |
| `{{ cookiecutter.api_slug }}/` | Yes | The API service |
| `{{ cookiecutter.repo_slug }}-ui/` | Yes | The UI, created separately from this template |

---

## API

```
{{ cookiecutter.api_slug }}/
├── app/
│   ├── main.py               App factory — startup config validation, routers, lifespan
│   ├── api/                  HTTP routes only. No business logic.
│   ├── core/                 Config layer — settings and business-owned YAML loading
{%- if cookiecutter.include_domain_layer == "yes" %}
│   ├── domain/               Deterministic business rules. Zero LLM dependency.
{%- endif %}
│   ├── workers/              Pipeline orchestration — the business logic lives here
│   │   └── {{ cookiecutter.pipeline_name }}/
│   │       ├── graph.py       The only place graph wiring exists
│   │       ├── handler.py     Entry point — builds initial state, runs the graph
│   │       ├── state.py       The single TypedDict threaded through every node
│   │       └── nodes/         One file per pipeline step
{%- if cookiecutter.include_services_layer == "yes" %}
│   ├── services/             Thin clients for systems this app does not own
{%- endif %}
│   ├── infra/                Infrastructure-level concerns
│   │   ├── llm/              Provider factory + one adapter per provider
│   │   ├── prompts/          Versioned prompt loading + startup validation
{%- if cookiecutter.include_sqs == "yes" %}
│   │   ├── sqs/              Publish/consume, DLQ handling, queue bootstrap
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
│   │   └── db/               All database access — one module per table/concern
{%- endif %}
│   ├── schemas/              Shared Pydantic contracts — the only shapes crossing layers
│   └── utils/                Logging, exceptions. No dependency on any other layer.
{%- if cookiecutter.include_business_config == "yes" %}
├── config/                   Business-owned static config, validated on startup
{%- endif %}
├── tests/                    unit / integration{% if cookiecutter.include_eval_harness == "yes" %} / eval{% endif %}
{%- if cookiecutter.include_docker == "yes" %}
├── docker-compose.yml        This service's local stack
├── Dockerfile
{%- endif %}
├── .env.example
├── requirements.in / .txt    Runtime deps — .in is edited, .txt is compiled
├── requirements-dev.in / .txt
├── pyproject.toml            Tooling config only (ruff, mypy, pytest)
└── run.py
```

### Layer responsibilities

| Layer | Folder | Owns | Must not |
|---|---|---|---|
| API | `app/api/` | Parse a request, call a worker, shape the response. Every endpoint returns `APIResponse[T]`. | Hold business logic, or return a raw dict |
| Config | `app/core/` | `Settings`{% if cookiecutter.include_business_config == "yes" %} and the `config/` YAML loader{% endif %}. The only reader of env vars. | Be bypassed — nothing else calls `os.getenv()` |
{%- if cookiecutter.include_domain_layer == "yes" %}
| Domain | `app/domain/` | Candidate generation, scoring, matching, conflict rules, confidence caps. Pure functions. | Import `app/infra/llm/`, or reach a DB driver directly |
{%- endif %}
| Worker | `app/workers/` | The pipeline — graph wiring, state, one node per step | Execute an outbound action without an operator confirming |
{%- if cookiecutter.include_services_layer == "yes" %}
| Service | `app/services/` | One package per external system; that contract is known only here | Contain business logic |
{%- endif %}
| Infrastructure | `app/infra/` | LLM providers, prompt versions{% if cookiecutter.include_sqs == "yes" %}, queue{% endif %}{% if cookiecutter.include_db == "yes" %}, database{% endif %} | Call back up into a higher layer |
| Schema | `app/schemas/` | Pydantic models only | Contain any logic |
| Utility | `app/utils/` | `get_logger()` and the exception hierarchy | Import from any other layer |

### Boundaries that must hold

- **Data flow is unidirectional.** Each layer calls only the layer below it, never above.
- **No raw `dict` crosses a layer boundary** — not an event payload, not an LLM structured
  output, not a service-client call. Every shape is a Pydantic model in `app/schemas/`.
- **Graph wiring lives in exactly one file.** Nodes never call each other directly. A new step is
  a new node plus an edge, never a second responsibility added to an existing node.
- **Each node is a pure function of the shared state** — state in, state out, no hidden global
  state. A conditional branch is graph routing logic, not an `if` buried inside another node.
- **Output validation is plain code, never a second LLM call** grading the first. It rejects any
  model output carrying a number, date, or amount absent from the input.
{%- if cookiecutter.include_domain_layer == "yes" %}
- **`app/domain/` never imports `app/infra/llm/`.** Deterministic logic must be callable and
  unit-testable with no LLM present. `app/workers/` is the only place that sequences domain work
  into an LLM call.
{%- endif %}
{%- if cookiecutter.include_sqs == "yes" %}
- **A queue message is deleted only after its handler commits.** A crash in between means
  redelivery, so the pipeline must be safe to run twice on the same `event_id`. A handler that
  raises leaves its message on the queue so it can redeliver and eventually reach the DLQ.
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
- **All database access goes through `app/infra/db/`** — no raw SQL or driver call anywhere else.
  Schema changes go through a checked-in DDL script, never an ad-hoc unrecorded change.
{%- endif %}
- **Nothing auto-executes.** The LLM proposes structured output; an operator confirms before any
  outbound action, write-back, or send.

### Prompt versioning

`app/infra/prompts/versions/vX.Y.Z.yaml`, one key per distinct LLM call — two calls are never
merged into one prompt. Bump the file rather than editing in place, and record in its header what
changed and why. The active version comes from `PROMPT_VERSION`, is validated at startup, and is
logged on every run so any output traces back to the exact prompt that produced it.

### Configuration
{% if cookiecutter.include_business_config == "yes" %}
This service has both kinds, and they must not overlap.

| | Owned by | Read through | Holds |
|---|---|---|---|
| `config/*.yaml` | The business | `app/core/yaml_config.py` | Which class routes where, approved templates, sensitivity rules |
| `.env` | Engineering | `app/core/config.py` | Provider, model, effort, prompt version, thresholds, connection targets, secrets |

`config/` is validated at startup: a missing key fails the boot rather than defaulting silently.
It sits beside `app/`, not inside it, because it is data a non-engineer edits and an environment
overrides — not part of the importable package.

Never mirror a value in both. A second copy drifts, and a YAML nobody reads is worse than no YAML
at all.
{%- else %}
All configuration is engineering-owned and lives in `.env`, read through `app/core/config.py` —
the only place environment variables are read. Nothing else calls `os.getenv()`.

There is no `config/` directory in this service. Add one only when a value is genuinely decided by
someone outside engineering — a routing map, an approved template set, a business rule table.
When that happens it sits beside `app/` rather than inside it, is loaded by path at startup, and
fails the boot loudly if a required key is missing. A YAML that only engineering edits belongs in
`.env` instead.
{%- endif %}

### Tests

| Directory | Scope | Runs with |
|---|---|---|
| `tests/unit/` | One file per `app/` module. All external I/O mocked. | `pytest` |
| `tests/integration/` | Against local infrastructure, never a real external system. | `pytest --run-integration` |
{%- if cookiecutter.include_eval_harness == "yes" %}
| `tests/eval/` | Scores the pipeline against labelled samples. The only suite that calls a real LLM. | `pytest tests/eval --run-eval` |
{%- endif %}

`tests/unit/test_scaffolding.py` ships as a smoke check — delete it once real tests cover the
same ground.
{%- if cookiecutter.include_eval_harness == "yes" %}

The eval harness reports three separate numbers — classification accuracy, escalation recall, and
ungrounded-number count. Never average them into one score: they fail for different reasons and
carry different thresholds. Targets are in `tech-stack.md`. Re-run after every prompt-version
bump and record the numbers against that version.
{%- endif %}

---

## UI

```
{{ cookiecutter.repo_slug }}-ui/
├── src/
│   ├── main.tsx              Entry point — providers, router mount
│   ├── routes/               One file per route. Composition only, no fetching.
│   ├── features/             One folder per domain feature — the unit of ownership
│   │   └── <feature>/
│   │       ├── components/    Presentational, feature-scoped
│   │       ├── hooks/         Server-state and form hooks for this feature
│   │       ├── api.ts         The API calls this feature makes
│   │       └── schemas.ts     Zod schemas — parse every response at the boundary
│   ├── components/           Shared presentational components used by 2+ features
│   ├── lib/                  api client, query client, formatters, guards
│   ├── types/                Types shared across features
│   └── styles/
├── public/
├── .env.example
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── docker-compose.yml        The UI stack — separate from the API stack
```

### Layer responsibilities

| Layer | Folder | Owns | Must not |
|---|---|---|---|
| Route | `src/routes/` | Layout and composition for one URL | Fetch data or hold business logic |
| Feature | `src/features/<name>/` | Everything one domain feature needs — components, hooks, its API calls, its schemas | Import another feature's internals |
| Shared component | `src/components/` | Presentational components used by two or more features | Call the API or know about a domain |
| Lib | `src/lib/` | The HTTP client, the query client, formatters, type guards | Contain feature-specific logic |
| Types | `src/types/` | Shapes crossing feature boundaries | Duplicate a Zod-inferred type |

### Boundaries that must hold

- **A feature is the unit of ownership.** Cross-feature use goes through `src/components/`,
  `src/lib/`, or `src/types/` — never by reaching into another feature's folder.
- **Every API response is parsed by a Zod schema at the boundary.** A response that fails to
  parse is an error, not a partially-rendered screen. `unknown` in, typed out.
- **Server state is not client state.** Data from the API lives in the query cache; only genuine
  UI state — open dialogs, draft input, selections — lives in component state.
- **No `fetch` in a component.** Requests go through the client in `src/lib/` via a feature hook.
- **No secret reaches this repo.** The UI is public; anything sensitive stays behind the API.

---

## Boundary

What crosses between the two repos, and who owns each side.

| Concern | Owner | Rule |
|---|---|---|
| Endpoint paths and methods | API | Additive changes only. A breaking change needs a new path or a version prefix. |
| Response shape | API | Every response is wrapped in `APIResponse<T>` — `status`, `message`, `data`. The UI relies on that envelope for both success and error paths. |
| The extraction taxonomy | API | A closed set. Adding a class is an API release the UI must handle before it ships. |
| Zod schemas mirroring API shapes | UI | Live in the consuming feature. When the API changes a shape, the schema is the first thing to update. |
| Error semantics | API | HTTP status plus `message`. The UI never parses `message` to decide behaviour — status and an explicit field do that. |
| Operator actions | Both | The API exposes them as explicit endpoints; the UI never infers one from a state transition. Nothing auto-executes on either side. |

### Contract changes

The OpenAPI schema the API serves at `/docs` is the source of truth for the shapes. When a shape
changes:

1. Update the API, keeping the old shape working if anything is already deployed
2. Update the Zod schema in the UI and the code that reads it
3. Only then remove the old shape from the API

Neither repo pins the other version, so a shape change that skips step 1 breaks a running UI.
Note the change in `tech-stack.md` under `## Shared` when it affects the contract format itself.
