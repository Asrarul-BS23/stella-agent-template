# Modified by: {{ cookiecutter.author_name }}
"""Scores the pipeline against the labelled sample set and reports each metric separately."""

from dataclasses import dataclass, field
from typing import Any

from app.workers.{{ cookiecutter.pipeline_name }}.handler import run_pipeline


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
    """Run every sample through the pipeline and accumulate the three headline metrics."""
    report = EvalReport()
    for sample in samples:
        expected = sample["expected"]
        final = await run_pipeline(sample["sample_id"], sample["source_text"])
        extraction = final["extraction"]
        report.total += 1

        if extraction is None:
            report.failures.append(f"{sample['sample_id']}:no_extraction")
            continue

        if extraction.extraction_class == expected["extraction_class"]:
            report.correct_class += 1
        else:
            report.failures.append(
                f"{sample['sample_id']}:class_{extraction.extraction_class}"
                f"_expected_{expected['extraction_class']}"
            )

        if expected.get("escalation_detected"):
            report.escalations_expected += 1
            if extraction.escalation_detected:
                report.escalations_caught += 1
            else:
                report.failures.append(f"{sample['sample_id']}:escalation_missed")

        report.ungrounded_numbers += sum(
            1 for error in final["validation_errors"] if error.startswith("ungrounded_number")
        )
    return report
