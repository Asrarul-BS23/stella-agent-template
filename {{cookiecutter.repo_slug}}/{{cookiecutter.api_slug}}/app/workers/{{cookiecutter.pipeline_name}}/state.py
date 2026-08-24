# Modified by: {{ cookiecutter.author_name }}
"""Shared LangGraph state contract for the {{ cookiecutter.pipeline_name }} pipeline nodes.

One TypedDict threaded through every node — no ad-hoc dicts invented along the way.
"""

from typing import Optional, TypedDict

from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractionResult


class {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State(TypedDict):
    """State dict carried through every {{ cookiecutter.pipeline_name }} node."""

    subject_id: str
    source_text: str
    prompt_version: Optional[str]
    extraction: Optional[ExtractionResult]
    validation_errors: list[str]
    routed_to: Optional[str]
    requires_human_review: bool
