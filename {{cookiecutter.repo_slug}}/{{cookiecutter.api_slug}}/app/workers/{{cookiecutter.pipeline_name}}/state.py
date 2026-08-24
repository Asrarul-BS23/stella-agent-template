# Modified by: {{ cookiecutter.author_name }}
"""Shared LangGraph state contract for the {{ cookiecutter.pipeline_name }} pipeline nodes.

One TypedDict threaded through every node — no ad-hoc dicts invented along the way. Add a field
here when a node needs to hand something downstream; never pass a side channel.
"""

from typing import TypedDict

from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractionResult


class {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State(TypedDict):
    """State dict carried through every {{ cookiecutter.pipeline_name }} node."""

    subject_id: str
    source_text: str
    prompt_version: str | None
    extraction: ExtractionResult | None
    validation_errors: list[str]
    routed_to: str | None
    requires_human_review: bool
