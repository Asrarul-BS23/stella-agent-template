# Modified by: {{ cookiecutter.author_name }}
"""Data contracts for the {{ cookiecutter.pipeline_name }} pipeline — the LLM's structured output shape.

Replace the placeholder taxonomy and entity fields with this project's real domain terms; the
shape (closed Literal class + confidence + extracted entities + evidence) is the part to keep.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field

# A closed set of outcomes is a Literal, never a free string — the validator relies on that.
ExtractionClass = Literal[
    "CLASS_A",
    "CLASS_B",
    "CLASS_C",
    "OTHER",
]

Confidence = Literal["high", "medium", "low"]


class ExtractedEntities(BaseModel):
    """Entities the model lifted out of the source text — every field optional by design."""

    subject_name: Optional[str] = None
    reference_id: Optional[str] = None
    amount: Optional[str] = None
    effective_date: Optional[str] = None


class ExtractionResult(BaseModel):
    """The single structured object the classification/extraction LLM call must return."""

    extraction_class: ExtractionClass
    confidence_score: float = Field(ge=0.0, le=1.0)
    confidence_band: Confidence
    entities: ExtractedEntities
    # One evidence line per claim — the validator rejects output whose evidence isn't in the source.
    evidence: list[str] = Field(min_length=1)
    escalation_detected: bool
