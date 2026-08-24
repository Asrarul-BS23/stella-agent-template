# Modified by: {{ cookiecutter.author_name }}
"""Scores the pipeline against the labelled sample set and reports each metric separately.

Never average the metrics into one score — they fail for different reasons and carry different
thresholds. See README.md in this directory for the targets.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvalReport:
    """Per-metric scores for one eval run against one prompt version."""

    total: int = 0
    correct_class: int = 0
    escalations_expected: int = 0
    escalations_caught: int = 0
    ungrounded_numbers: int = 0
    failures: list[str] = field(default_factory=list)

    @property
    def classification_accuracy(self) -> float:
        """Share of samples whose extraction_class matched the label."""
        return self.correct_class / self.total if self.total else 0.0

    @property
    def escalation_recall(self) -> float:
        """Share of labelled escalations the pipeline actually flagged."""
        if not self.escalations_expected:
            return 1.0
        return self.escalations_caught / self.escalations_expected


async def score_samples(samples: list[dict[str, Any]]) -> EvalReport:
    """Run every sample through the pipeline and accumulate the headline metrics."""
    raise NotImplementedError
