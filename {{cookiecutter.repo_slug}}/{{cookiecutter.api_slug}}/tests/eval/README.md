# Eval harness

Scores the {{ cookiecutter.pipeline_name }} pipeline against a labelled sample set. This is the only suite that
calls a real LLM, so it is opt-in:

```bash
pytest tests/eval --run-eval
```

## What belongs here

- `loader.py` — reads the labelled samples off disk
- `runner.py` — runs each sample through the pipeline and accumulates the metrics
- `test_eval_thresholds.py` — asserts the thresholds, marked `@pytest.mark.eval`
- `samples/` — one JSON file per case

Sample shape:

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

## Metrics

Report each as its own number. Never average them into one score — they fail for different
reasons and carry different thresholds.

| Metric | Target |
|---|---|
| Classification accuracy | ≥ 90% |
| Escalation recall | ≥ 95% |
| Ungrounded-number count | 0 |

A single ungrounded number is a hallucination, not a rounding error — the target is zero, not
"low".

Re-run the harness after every prompt-version bump and record the numbers against that version.
