# Eval harness

Scores the {{ cookiecutter.pipeline_name }} pipeline against a labelled sample set. This is the only
suite that calls a real LLM, so it is opt-in:

```bash
pytest tests/eval --run-eval
```

## Samples

One JSON file per case in `samples/`, shaped as:

```json
{
  "sample_id": "sample_001",
  "source_text": "...",
  "expected": {
    "extraction_class": "CLASS_A",
    "escalation_detected": true,
    "entities": {"reference_id": "ACC-4821"}
  }
}
```

## Reported metrics

Each is reported as its own number — never averaged into one score, because they fail for
different reasons and have different thresholds:

| Metric | Target |
|---|---|
| Classification accuracy | ≥ 90% |
| Escalation recall | ≥ 95% |
| Ungrounded-number count | 0 |

Re-run the harness after every prompt-version bump and record the numbers against that version.
