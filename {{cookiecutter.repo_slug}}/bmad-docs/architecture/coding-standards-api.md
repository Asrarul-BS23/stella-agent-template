# Coding Standards — API (Python)

Code-style and implementation conventions for the `{{ cookiecutter.api_slug }}` repo only. What
gets built, on what stack, with what event shapes lives in `tech-stack.md` and
`project-structure.md` — this document does not repeat it. The UI has its own standards in
`coding-standards-ui.md`.

## File size

- Max ~250 lines per file — split into smaller modules if exceeded
- One responsibility per file — each pipeline step gets its own file under `workers/{{ cookiecutter.pipeline_name }}/nodes/`

## Types & interface contracts

- Type hints mandatory on all functions and class attributes
- No `Any` — use `Union`, `Optional`, `TypedDict`, `Literal`
- All request/response shapes are Pydantic models — no raw `dict` crossing a layer boundary
- All config loaded through the single settings object — never `os.getenv()` elsewhere
- Pipeline state between steps is one `TypedDict` — no ad-hoc dicts invented along the way
- A closed set of values is a `Literal` type, never a free string

## Naming

- Names reflect domain, not implementation — `escalation_detected`, `confidence_threshold`, not `flag`, `mode`, `output_list`
- Function names describe the business action — `classify_extract`, `route_outcome`, not `process`, `handle`, `do_step_3`
- Class names reflect the domain concept — `ExtractionResult`, `RoutingDecision`, not `Data`, `Result`, `Payload`
- Boolean names read as a yes/no question about the domain — `escalation_detected`, `requires_human_review`

## Functions

- Max 30 lines — split if longer
- Single purpose — never combine two distinct responsibilities in one function or pipeline step
- No more than 3 positional args — use keyword args or a model instead
- No mutable default args

## Error handling

- Custom exceptions in one dedicated module — no bare `except:` or `except Exception:` in business logic
- Endpoints return structured error responses, never a raw string
- A failure expected to happen sometimes gets its own named exception, so the caller knows exactly what went wrong
- Retryable failures follow an explicit retry-then-fail policy — never swallowed silently
- A deterministic misconfiguration is not retried — it will not self-resolve by waiting

## Logging

- Use the shared logger, never `print()`
- Structured logging — context via `extra`, not string interpolation
- `DEBUG` internal steps, `INFO` pipeline stage entry/exit, `WARNING` validation flags, `ERROR` failures
- Never log source content or subject-identifying detail at `INFO` or above — log the generated ID only

```python
logger.info("Extraction complete", extra={"subject_id": "subj_123", "confidence_score": 0.96})
logger.warning("Confidence below threshold — routing to human review", extra={"subject_id": "subj_123"})
```

## API response pattern

Every endpoint returns the shared wrapper — no raw, unwrapped returns.

```python
@router.get("/health", response_model=APIResponse[None])
async def health() -> APIResponse[None]:
    return APIResponse(status="success", message="OK", data=None)
```

## Async

- All endpoints are `async def`; all external I/O is async
- No blocking calls inside an async function — no `time.sleep()`
- Anything that ingests new work hands off before doing anything slow — never block the intake loop

## Config-driven business logic

- A mapping owned by the business, not engineering, is data — never a hardcoded `if`/`elif` chain keyed on a business value
{%- if cookiecutter.include_business_config == "yes" %}
- Business-owned mappings live in `config/`, loaded through `app/core/yaml_config.py`
{%- else %}
- This service has no `config/` directory yet; the first business-owned mapping introduces one, beside `app/` rather than inside it
{%- endif %}
- Config required for correct operation fails startup loudly if missing or malformed — never a silent default that masks a real gap

## LangGraph

- Each node is a pure function of the shared state — state in, state out, no hidden global state
- Graph wiring lives in exactly one place — nodes never call each other directly
- A conditional branch is graph routing logic, not an `if` buried inside an unrelated node
- A new step is a new node and edge, not an inflated existing node

## LLM calls

- The provider is resolved from config — swapping provider or model is a `.env` change plus at most one adapter file
- Every prompt is a versioned file; the active version is recorded on each run so output traces back to the exact prompt
- Structured output is a Pydantic schema, never a parsed string
- Depth of reasoning is set with `effort`, never a fixed thinking-token budget — current Claude models reject `budget_tokens` with a 400
- Model IDs are exact and hyphenated (`claude-opus-5`, `claude-haiku-4-5`) — a dotted or date-suffixed ID is a 404

## Validator

- Validation functions are pure — no side effects, no I/O
- Each distinct check is its own function, not one monolithic `validate()`
- A validator returns a structured result naming which check failed, not a pass/fail boolean
- Validation is plain code — never a second LLM call grading the first

## Tests

- `pytest` only, `pytest-asyncio` for async
- Mock all external I/O in unit tests; integration tests run against local infrastructure
- Test names describe the behaviour under test, e.g.
  `test_validate_output_rejects_a_number_absent_from_the_source()`, not `test_validator_2()`
- `tests/unit/test_scaffolding.py` ships as a placeholder — replace it with one test file per
  `app/` module as each layer is implemented
{%- if cookiecutter.include_eval_harness == "yes" %}
- The eval suite is the only place a real LLM is called, and it is opt-in (`--run-eval`)
{%- endif %}

## Comments & docstrings

- Every function gets a one-line docstring stating its purpose — no parameter listing
- Inline comments only when the WHY is non-obvious: a workaround, a constraint, an invariant a future reader could break by accident
- No `TODO` left in merged code — track it as an open task
