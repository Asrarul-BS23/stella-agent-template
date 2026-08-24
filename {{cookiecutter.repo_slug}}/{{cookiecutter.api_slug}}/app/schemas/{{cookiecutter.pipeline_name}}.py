# Modified by: {{ cookiecutter.author_name }}
"""Data contracts for the {{ cookiecutter.pipeline_name }} pipeline — the LLM's structured output shape.

Replace the placeholder taxonomy and entity fields with this project's real domain terms. The
shape is the part to keep: a closed Literal class, a confidence score, extracted entities, and one
evidence line per claim so the validator has something deterministic to check.
"""

from typing import Literal

from pydantic import BaseModel, Field

# A closed set of outcomes is a Literal, never a free string.
ExtractionClass = Literal["CLASS_A", "CLASS_B", "OTHER"]


class ExtractedEntities(BaseModel):
    """Entities the model lifted out of the source text — every field optional by design."""

    reference_id: str | None = None
    amount: str | None = None
    effective_date: str | None = None


class ExtractionResult(BaseModel):
    """The single structured object the classification/extraction LLM call must return."""

    extraction_class: ExtractionClass
    confidence_score: float = Field(ge=0.0, le=1.0)
    entities: ExtractedEntities
    evidence: list[str] = Field(min_length=1)
    escalation_detected: bool
