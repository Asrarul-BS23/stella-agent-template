# Modified by: {{ cookiecutter.author_name }}
"""Unit tests for the deterministic validator — all external I/O is mocked out by construction."""

from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractedEntities, ExtractionResult
from app.workers.{{ cookiecutter.pipeline_name }}.handler import initial_state
from app.workers.{{ cookiecutter.pipeline_name }}.nodes.validate_output import validate_output


def _extraction(evidence: list[str]) -> ExtractionResult:
    """Build an extraction result carrying the given evidence lines."""
    return ExtractionResult(
        extraction_class="CLASS_A",
        confidence_score=0.95,
        confidence_band="high",
        entities=ExtractedEntities(reference_id="ACC-4821"),
        evidence=evidence,
        escalation_detected=True,
    )


async def test_validate_output_accepts_evidence_quoted_from_the_source(source_text: str) -> None:
    state = initial_state("subject-1", source_text)
    state["extraction"] = _extraction(["Reference ID ACC-4821 was raised on 14 March 2026"])

    result = await validate_output(state)

    assert result["validation_errors"] == []


async def test_validate_output_rejects_a_number_absent_from_the_source(source_text: str) -> None:
    state = initial_state("subject-1", source_text)
    state["extraction"] = _extraction(["an amount of 99,999 was raised"])

    result = await validate_output(state)

    assert any(error.startswith("ungrounded_number") for error in result["validation_errors"])


async def test_validate_output_reports_no_extraction_when_the_llm_step_was_skipped(
    source_text: str,
) -> None:
    result = await validate_output(initial_state("subject-1", source_text))

    assert result["validation_errors"] == ["no_extraction"]
