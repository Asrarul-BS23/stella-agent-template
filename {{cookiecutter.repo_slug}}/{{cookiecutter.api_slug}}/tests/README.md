# tests/

| Directory | Scope | How it runs |
|---|---|---|
| `unit/` | One file per `app/` module. All external I/O mocked. | `pytest` |
| `integration/` | Against local infrastructure, never a real external system. | `pytest --run-integration` |
{%- if cookiecutter.include_eval_harness == "yes" %}
| `eval/` | Scores the pipeline against labelled samples. Calls a real LLM. | `pytest tests/eval --run-eval` |
{%- endif %}

`conftest.py` seeds the env vars `Settings` needs and registers the two opt-in flags, so a plain
`pytest` run stays fast and offline.

## Conventions

- `pytest` only, `pytest-asyncio` for async tests (`asyncio_mode = "auto"` is already set)
- Test names describe the behaviour under test, e.g.
  `test_validate_output_rejects_a_number_absent_from_the_source()`, not `test_validator_2()`
- Mark integration tests `@pytest.mark.integration` and eval tests `@pytest.mark.eval` — an
  unmarked slow test will run in everyone's default `pytest`
