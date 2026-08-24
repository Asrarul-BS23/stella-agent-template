# Tech Stack — {{ cookiecutter.project_name }}

## Architecture

| Concern | Pattern |
|---|---|
| Overall style | Layered — API → Worker{% if cookiecutter.include_services_layer == "yes" %} → Service{% endif %} → Infrastructure → Config |
| Pattern type | Bounded extraction: unstructured input → LLM structured output against a strict schema with a confidence score → deterministic validation → human confirmation. The LLM proposes; it never executes |
{%- if cookiecutter.include_sqs == "yes" %}
| Event processing | Event-driven async — intake publishes one event per unit of work, a worker consumes independently |
{%- endif %}
| Data flow | Unidirectional — each layer calls only the layer below it |
| LLM orchestration | LangGraph — `classify_extract` → `validate_output` → `route_outcome` |
| Provider abstraction | LangChain `BaseChatModel` — provider and model resolved from config; adding one is one adapter file plus a registry entry |
| Human confirmation | Every result lands in a review destination; nothing auto-sends or auto-writes |

## Runtime & framework

| Layer | Technology |
|---|---|
| Language | Python {{ cookiecutter.python_version }}+ |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic v2 |
| Config management | pydantic-settings |
| Package management | {% if cookiecutter.dep_manager == "uv" %}`uv` — `pyproject.toml` resolved into a committed `uv.lock`{% else %}`pip-tools` — `requirements.in` compiled to a pinned `requirements.txt`{% endif %} |

## LLM & AI

| Component | Choice | Notes |
|---|---|---|
| Orchestration | LangGraph + LangChain | One `TypedDict` state carried through every node |
| Active provider | `{{ cookiecutter.llm_provider }}` | Switching is a `.env` change, not a code change |
| Active model | `{{ cookiecutter.llm_model }}` | Exact hyphenated model ID — no dots, no date suffix |
| Reasoning depth | `LLM_EFFORT` (default `high`) | `effort`, not a fixed thinking-token budget |
| Structured output | Pydantic schema → `with_structured_output` | `ExtractionResult` — closed `Literal` taxonomy + confidence + entities + evidence |
| Grounding | Evidence line per claim | Every claim quotes its source span; a claim with no source span is rejected in code |
| Escalation detection | High-recall by design | The prompt defaults to flagging when uncertain — a miss is worse than a false alarm |
| Prompt management | Versioned YAML under `app/infra/prompts/versions/` | Bump the file, never edit in place; the active version is validated at startup and logged per run |
| Retry policy | 3 attempts, exponential backoff | A misconfiguration raises immediately instead of burning retries |
{%- if cookiecutter.include_sqs == "yes" %}

## Event bus

| Component | Choice | Notes |
|---|---|---|
| Queue | AWS SQS (LocalStack locally) | Retry-with-backoff, DLQ, and dedup without custom code |
| Dead letter | SQS DLQ + a depth watcher | A poison message surfaces instead of rotting silently |
| Event naming | dot-notation | `{{ cookiecutter.pipeline_name }}.requested`{% if cookiecutter.include_gdpr_worker == "yes" %}, `subject.erasure_requested`{% endif %} |
| Payload | Typed Pydantic envelope | `event_type`, `event_id` (idempotency key), `subject_id`, `timestamp`, `data` |
{%- if cookiecutter.include_db == "yes" %}
| Idempotency | Dedup table keyed on `event_id` | Guards against double-processing on redelivery |
{%- endif %}
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}

## Database

| Component | Choice | Notes |
|---|---|---|
| Persistence | MSSQL | Idempotency dedup, derived artifacts, review-queue state |
| Access | SQLAlchemy async + aioodbc | One module per table/concern — no raw SQL in business logic |
| Schema changes | Checked-in DDL under `scripts/` | Never an ad-hoc, unrecorded schema change |
{%- endif %}

## Testing

| Component | Choice | Notes |
|---|---|---|
| Framework | `pytest` + `pytest-asyncio` | |
| HTTP mocking | `respx` | |
{%- if cookiecutter.include_sqs == "yes" %}
| AWS mocking | `moto` | |
{%- endif %}
{%- if cookiecutter.include_eval_harness == "yes" %}
| Eval harness | `tests/eval/runner.py` | Classification accuracy ≥90%, escalation recall ≥95%, zero ungrounded numbers — reported as three separate numbers |
{%- endif %}

## Code quality

| Component | Choice |
|---|---|
| Lint + format | `ruff` (line length 100) |
| Type checking | `mypy --strict` |

## Environment variables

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
