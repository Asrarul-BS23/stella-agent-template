# Modified by: {{ cookiecutter.author_name }}
"""Entry point into the {{ cookiecutter.pipeline_name }} pipeline — builds initial state and runs the graph."""

{% if cookiecutter.include_sqs == "yes" -%}
from app.infra.sqs.schemas import EventEnvelope
{% endif -%}
from app.utils.logging import get_logger
from app.workers.{{ cookiecutter.pipeline_name }}.graph import get_{{ cookiecutter.pipeline_name }}_graph
from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State

logger = get_logger(__name__)


def initial_state(subject_id: str, source_text: str) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Build the starting state for one pipeline run."""
    return {
        "subject_id": subject_id,
        "source_text": source_text,
        "prompt_version": None,
        "extraction": None,
        "validation_errors": [],
        "routed_to": None,
        "requires_human_review": False,
    }


async def run_pipeline(subject_id: str, source_text: str) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Run the full {{ cookiecutter.pipeline_name }} graph over one input and return the final state."""
    logger.info("Pipeline started", extra={"subject_id": subject_id})
    graph = get_{{ cookiecutter.pipeline_name }}_graph()
    final: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State = await graph.ainvoke(
        initial_state(subject_id, source_text)
    )
    logger.info(
        "Pipeline finished",
        extra={"subject_id": subject_id, "routed_to": final["routed_to"]},
    )
    return final
{% if cookiecutter.include_sqs == "yes" %}

async def dispatch_event(envelope: EventEnvelope) -> None:
    """Route a consumed event to the pipeline, ignoring types this worker does not own."""
    if envelope.event_type != "{{ cookiecutter.pipeline_name }}.requested":
        logger.debug("Event ignored", extra={"event_type": envelope.event_type})
        return
    await run_pipeline(envelope.subject_id, str(envelope.data.get("source_text", "")))
{%- endif %}
