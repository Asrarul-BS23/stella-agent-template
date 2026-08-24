# Modified by: {{ cookiecutter.author_name }}
"""Deterministic domain rules — plain code, zero LLM dependency, callable in a unit test.

This layer never imports app.infra.llm. Sequencing deterministic work into an LLM call is the
workflow layer's job, not this one's.
"""

from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractionResult

_CONFLICT_CONFIDENCE_CAP = 0.60


def cap_confidence_on_conflict(extraction: ExtractionResult, *, conflict: bool) -> ExtractionResult:
    """Cap a confidence score in code when a domain conflict exists, whatever the LLM assigned."""
    if not conflict or extraction.confidence_score <= _CONFLICT_CONFIDENCE_CAP:
        return extraction
    return extraction.model_copy(update={"confidence_score": _CONFLICT_CONFIDENCE_CAP})
