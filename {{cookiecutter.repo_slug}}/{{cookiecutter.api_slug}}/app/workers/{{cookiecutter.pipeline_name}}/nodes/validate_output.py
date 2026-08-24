# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — deterministic post-LLM validation. Plain code, never a second LLM call.

Each distinct check is its own function returning a named reason, so a caller knows exactly which
check failed rather than only that something did.
"""

from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State


async def validate_output(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Run every grounding check against the extraction and record failures on state."""
    raise NotImplementedError
