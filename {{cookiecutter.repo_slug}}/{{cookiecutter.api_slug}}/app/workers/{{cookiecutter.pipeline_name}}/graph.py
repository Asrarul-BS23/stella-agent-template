# Modified by: {{ cookiecutter.author_name }}
"""Sole owner of the {{ cookiecutter.pipeline_name }} graph wiring — node registration and edges only.

Nodes never call each other directly. A new step is a new node plus an edge, never a second
responsibility bolted onto an existing node.
"""

from functools import lru_cache

from langchain_core.runnables import Runnable
from langgraph.graph import END, START, StateGraph

from app.workers.{{ cookiecutter.pipeline_name }}.nodes.classify_extract import classify_extract
from app.workers.{{ cookiecutter.pipeline_name }}.nodes.route_outcome import route_outcome
from app.workers.{{ cookiecutter.pipeline_name }}.nodes.validate_output import validate_output
from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State


@lru_cache
def get_{{ cookiecutter.pipeline_name }}_graph() -> Runnable[{{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State, {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State]:
    """Build and compile the {{ cookiecutter.pipeline_name }} pipeline graph, once per process."""
    builder = StateGraph({{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State)
    builder.add_node("classify_extract", classify_extract)
    builder.add_node("validate_output", validate_output)
    builder.add_node("route_outcome", route_outcome)

    builder.add_edge(START, "classify_extract")
    builder.add_edge("classify_extract", "validate_output")
    builder.add_edge("validate_output", "route_outcome")
    builder.add_edge("route_outcome", END)

    return builder.compile()
