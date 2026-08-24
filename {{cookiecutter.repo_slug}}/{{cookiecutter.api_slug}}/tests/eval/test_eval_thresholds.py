# Modified by: {{ cookiecutter.author_name }}
"""Asserts the eval thresholds. Calls a real LLM — opt in with --run-eval."""

from typing import Any

import pytest

from tests.eval.runner import score_samples

_MIN_CLASSIFICATION_ACCURACY = 0.90
_MIN_ESCALATION_RECALL = 0.95


@pytest.mark.eval
async def test_pipeline_meets_every_eval_threshold(samples: list[dict[str, Any]]) -> None:
    report = await score_samples(samples)

    assert report.classification_accuracy >= _MIN_CLASSIFICATION_ACCURACY, report.failures
    assert report.escalation_recall >= _MIN_ESCALATION_RECALL, report.failures
    # A single ungrounded number is a hallucination, not a rounding error — the target is zero.
    assert report.ungrounded_numbers == 0, report.failures
