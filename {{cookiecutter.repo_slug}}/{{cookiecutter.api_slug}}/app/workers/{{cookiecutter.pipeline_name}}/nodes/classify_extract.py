# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — the classification/extraction LLM call, and nothing else."""

from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State


async def classify_extract(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Run the extraction LLM call and populate the structured result on state."""
    raise NotImplementedError
