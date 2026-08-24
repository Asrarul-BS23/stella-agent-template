# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — decide the destination. Nothing here executes an outbound action.

Map the outcome to a destination through config/routing_map.yaml, never an if/elif chain keyed on
a business value.
"""

from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State


async def route_outcome(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Resolve the destination for this item and record whether an operator must confirm it."""
    raise NotImplementedError
