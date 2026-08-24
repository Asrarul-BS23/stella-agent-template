# Modified by: {{ cookiecutter.author_name }}
"""Idempotency dedup on event_id — the guard that makes queue redelivery harmless."""

from app.infra.sqs.schemas import EventEnvelope


async def is_processed(event_id: str) -> bool:
    """Return True when this event_id has already been handled to completion."""
    raise NotImplementedError


async def mark_processed(envelope: EventEnvelope) -> None:
    """Record an event_id as handled, committing before the queue message is deleted."""
    raise NotImplementedError
