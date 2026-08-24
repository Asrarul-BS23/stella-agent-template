# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — deterministic post-LLM validation. Plain code, never a second LLM call.

Each check is its own function and returns a named reason, so a caller knows exactly which
check failed rather than only that something did.
"""

import re

from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractionResult
from app.utils.logging import get_logger
from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State

logger = get_logger(__name__)

_NUMBER_RE = re.compile(r"\d[\d,.]*")


def _numbers_are_grounded(extraction: ExtractionResult, source_text: str) -> list[str]:
    """Return a reason per number in the output that does not appear in the source text."""
    haystack = source_text.replace(",", "")
    reasons = []
    for line in extraction.evidence:
        for number in _NUMBER_RE.findall(line):
            if number.replace(",", "") not in haystack:
                reasons.append(f"ungrounded_number:{number}")
    return reasons


def _evidence_is_present(extraction: ExtractionResult, source_text: str) -> list[str]:
    """Return a reason per evidence line whose quoted span is absent from the source text."""
    normalised = " ".join(source_text.split()).lower()
    return [
        f"evidence_not_in_source:{line[:40]}"
        for line in extraction.evidence
        if " ".join(line.split()).lower() not in normalised
    ]


async def validate_output(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Run every grounding check against the extraction and record the failures on state."""
    extraction = state["extraction"]
    if extraction is None:
        return {**state, "validation_errors": ["no_extraction"]}

    errors = _numbers_are_grounded(extraction, state["source_text"]) + _evidence_is_present(
        extraction, state["source_text"]
    )
    if errors:
        logger.warning(
            "Extraction failed validation",
            extra={"subject_id": state["subject_id"], "errors": errors},
        )
    return {**state, "validation_errors": errors}
