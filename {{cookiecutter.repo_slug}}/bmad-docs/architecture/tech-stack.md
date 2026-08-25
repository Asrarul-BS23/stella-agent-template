# Tech Stack — {{ cookiecutter.project_name }}

## Shared

Decisions that bind both repos. Changing anything here is a change to the contract between them,
and needs the sequencing in `project-structure.md` under `## Boundary`.

| Concern | Decision |
|---|---|
| Product shape | Bounded extraction: unstructured input → LLM structured output against a strict schema with a confidence score → deterministic validation → human confirmation. The LLM proposes; it never executes. |
| Human confirmation | Every result lands in a review destination. Nothing auto-sends, auto-writes, or auto-books on either side. |
| API contract format | JSON over HTTP. Every response is wrapped in `APIResponse<T>` — `status`, `message`, `data` — for both success and error paths. |
| Contract source of truth | The OpenAPI schema the API serves at `/docs` |
| Error semantics | HTTP status plus a human-readable `message`. Behaviour is decided from the status and explicit fields, never by parsing `message`. |
| Versioning | Neither repo pins the other. Breaking changes are additive-then-remove, never in-place. |
| Environments | `.env` per repo, never committed. `.env.example` is committed and is the list of what must be set. |
| Local orchestration | One `docker-compose.yml` per repo, each starting its own service and dependencies. |
| Secrets | Only in the API repo. The UI ships to a browser and holds nothing sensitive. |

---

## API

### Architecture

| Concern | Pattern |
|---|---|
| Overall style | Layered — API → Worker{% if cookiecutter.include_services_layer == "yes" %} → Service{% endif %} → Infrastructure → Config |
{%- if cookiecutter.include_sqs == "yes" %}
| Event processing | Event-driven async — intake publishes one event per unit of work, a worker consumes independently |
{%- endif %}
| Data flow | Unidirectional — each layer calls only the layer below it |
| LLM orchestration | LangGraph — `classify_extract` → `validate_output` → `route_outcome` |
| Provider abstraction | LangChain `BaseChatModel` — provider and model resolved from config; adding one is one adapter file plus a registry entry |

### Runtime and framework

| Layer | Technology |
|---|---|
| Language | Python {{ cookiecutter.python_version }}+ |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic v2 |
| Config management | pydantic-settings |
| Package management | `pip-tools` — `requirements.in` compiled to a pinned `requirements.txt`; both committed |

### LLM

| Component | Choice | Notes |
|---|---|---|
| Orchestration | LangGraph + LangChain | One `TypedDict` state carried through every node |
| Active provider | `{{ cookiecutter.llm_provider }}` | Switching is a `.env` change, not a code change |
| Active model | `{{ cookiecutter.llm_model }}` | Exact hyphenated model ID — no dots, no date suffix |
| Reasoning depth | `LLM_EFFORT` (default `high`) | Use `effort`, never a fixed thinking-token budget — current Claude models reject `budget_tokens` with a 400 |
| Structured output | Pydantic schema via `with_structured_output` | Closed `Literal` taxonomy + confidence + entities + evidence |
| Grounding | One evidence line per claim | Every claim quotes its source span; a claim with no source span is rejected in code |
| Escalation detection | High-recall by design | The prompt defaults to flagging when uncertain — a miss is worse than a false alarm |
| Prompt management | Versioned YAML under `app/infra/prompts/versions/` | Bump the file, never edit in place; validated at startup and logged per run |
| Retry policy | 3 attempts, exponential backoff | A misconfiguration raises immediately instead of burning retries |
{%- if cookiecutter.include_sqs == "yes" %}

### Event bus

| Component | Choice | Notes |
|---|---|---|
| Queue | AWS SQS (LocalStack locally) | Retry-with-backoff, DLQ, and dedup without custom code |
| Dead letter | SQS DLQ + a depth watcher | A poison message surfaces instead of rotting silently |
| Event naming | dot-notation | `{{ cookiecutter.pipeline_name }}.requested`, `subject.erasure_requested` |
| Payload | Typed Pydantic envelope | `event_type`, `event_id` (idempotency key), `subject_id`, `timestamp`, `data` |
{%- if cookiecutter.include_db == "yes" %}
| Idempotency | Dedup table keyed on `event_id` | Guards against double-processing on redelivery |
{%- endif %}
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}

### Database

| Component | Choice | Notes |
|---|---|---|
| Persistence | MSSQL | Idempotency dedup, derived artifacts, review-queue state |
| Access | SQLAlchemy async + aioodbc | One module per table/concern — no raw SQL in business logic |
| Schema changes | Checked-in DDL under `scripts/` | Never an ad-hoc, unrecorded schema change |
{%- endif %}

### Testing and quality

| Component | Choice | Notes |
|---|---|---|
| Test framework | `pytest` + `pytest-asyncio` | `asyncio_mode = "auto"` |
| HTTP mocking | `respx` | |
{%- if cookiecutter.include_sqs == "yes" %}
| AWS mocking | `moto` | |
{%- endif %}
{%- if cookiecutter.include_eval_harness == "yes" %}
| Eval harness | `tests/eval/` | Classification accuracy ≥ 90%, escalation recall ≥ 95%, ungrounded-number count 0 — three separate numbers, never averaged |
{%- endif %}
| Lint and format | `ruff`, line length 100 | |
| Type checking | `mypy --strict` | |

### Environment variables

| Variable | Purpose |
|---|---|
| `LLM_PROVIDER` / `LLM_MODEL` | Active provider and model — swap without a code change |
| `LLM_EFFORT` | Reasoning depth: `low` … `max` |
{%- if cookiecutter.llm_provider == "anthropic" %}
| `ANTHROPIC_API_KEY` | Provider credential |
{%- elif cookiecutter.llm_provider == "openai" %}
| `OPENAI_API_KEY` | Provider credential |
{%- else %}
| `OLLAMA_BASE_URL` | Self-hosted endpoint |
{%- endif %}
| `PROMPT_VERSION` | Active prompt version — validated at startup |
| `CONFIDENCE_THRESHOLD` | Below this, an item routes to human review regardless of class |
{%- if cookiecutter.include_sqs == "yes" %}
| `SQS_QUEUE_URL` / `SQS_DLQ_URL` / `AWS_REGION` | Queue targets |
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
| `MSSQL_SERVER` / `MSSQL_DATABASE` | Database target |
{%- endif %}

---

## UI

### Runtime and framework

| Layer | Technology | Notes |
|---|---|---|
| Language | TypeScript | `strict: true`. JavaScript files are not accepted in this repo. |
| Framework | React | Function components and hooks only |
| Build tool | Vite | |
| Routing | React Router | One file per route under `src/routes/` |
| Package management | npm with a committed `package-lock.json` | The lockfile is what CI installs from |

### Data and state

| Concern | Choice | Notes |
|---|---|---|
| Server state | TanStack Query | Anything fetched from the API lives here, never in component state |
| Client state | React state and context | Only genuine UI state — open dialogs, draft input, selections |
| HTTP client | One wrapper in `src/lib/` | No `fetch` in a component; every call goes through a feature hook |
| Runtime validation | Zod | Every API response is parsed at the boundary. A parse failure is an error, not a half-rendered screen. |
| Forms | React Hook Form + Zod resolver | The same schema validates the form and the response |
| Types | Inferred from Zod schemas | Never hand-write a type that mirrors a schema |

### Presentation

| Concern | Choice |
|---|---|
| Styling | Tailwind CSS |
| Components | Radix primitives, wrapped locally in `src/components/` |
| Icons | One icon library, chosen once |

### Testing and quality

| Component | Choice | Notes |
|---|---|---|
| Test framework | Vitest | |
| Component testing | React Testing Library | Query by role and label, never by class name or test ID where a role exists |
| API mocking | MSW | Mock at the network boundary, not by stubbing the client |
| Lint | ESLint with the TypeScript plugin | |
| Format | Prettier | |
| Type checking | `tsc --noEmit` in CI | |

### Environment variables

Vite exposes only variables prefixed `VITE_`, and everything exposed reaches the browser.

| Variable | Purpose |
|---|---|
| `VITE_API_BASE_URL` | Where the API lives for this environment |

No credential, key, or secret belongs in this repo. If a call needs one, the API makes that call.
