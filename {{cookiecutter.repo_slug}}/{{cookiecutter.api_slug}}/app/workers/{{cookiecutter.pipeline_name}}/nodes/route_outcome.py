# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — decide the destination queue. Nothing here auto-executes an action."""

from app.core.config import get_settings
from app.core.yaml_config import load_yaml_config
from app.utils.logging import get_logger
from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State

logger = get_logger(__name__)

_HUMAN_FIRST_QUEUE = "human_review"


async def route_outcome(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Map the extraction class to a destination queue via config, never an if/elif chain."""
    settings = get_settings()
    extraction = state["extraction"]
    routing_map = load_yaml_config("routing_map")["classes"]

    low_confidence = extraction is None or extraction.confidence_score < settings.confidence_threshold
    escalated = extraction is not None and extraction.escalation_detected
    rejected = bool(state["validation_errors"])

    if low_confidence or escalated or rejected:
        destination = _HUMAN_FIRST_QUEUE
        requires_review = True
    else:
        destination = routing_map[extraction.extraction_class]
        requires_review = True  # Every item is still operator-confirmed in this design.

    logger.info(
        "Outcome routed",
        extra={
            "subject_id": state["subject_id"],
            "routed_to": destination,
            "low_confidence": low_confidence,
            "escalated": escalated,
            "validation_rejected": rejected,
        },
    )
    return {**state, "routed_to": destination, "requires_human_review": requires_review}
