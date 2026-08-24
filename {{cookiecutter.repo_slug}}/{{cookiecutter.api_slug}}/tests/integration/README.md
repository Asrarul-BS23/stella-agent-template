# Integration tests

Tests that run against local infrastructure{% if cookiecutter.include_sqs == "yes" %} (LocalStack){% endif %}{% if cookiecutter.include_db == "yes" %} and a local test database{% endif %},
not a real external system. Mark each one `@pytest.mark.integration` — the suite is skipped
unless `--run-integration` is passed:

```bash
pytest --run-integration
```
