# Modified by: {{ cookiecutter.author_name }}
"""Queue producer — the only place an event envelope is serialised onto the bus."""

from app.infra.sqs.schemas import EventEnvelope


async def publish_event(envelope: EventEnvelope, queue_url: str | None = None) -> None:
    """Publish one event envelope to the configured queue."""
    raise NotImplementedError
