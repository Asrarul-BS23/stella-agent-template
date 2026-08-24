# Modified by: {{ cookiecutter.author_name }}
"""End-to-end pipeline test against local infrastructure — opt in with --run-integration."""

import pytest

from app.workers.{{ cookiecutter.pipeline_name }}.handler import run_pipeline


@pytest.mark.integration
async def test_run_pipeline_routes_every_item_to_a_destination(source_text: str) -> None:
    final = await run_pipeline("subject-integration-1", source_text)

    assert final["routed_to"] is not None
    assert final["requires_human_review"] is True
