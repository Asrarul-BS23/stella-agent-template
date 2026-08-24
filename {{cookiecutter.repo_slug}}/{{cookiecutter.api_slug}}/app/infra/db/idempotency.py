# Modified by: {{ cookiecutter.author_name }}
"""Idempotency dedup on event_id — the guard that makes redelivery harmless."""

from sqlalchemy import text

from app.infra.db.mssql import get_engine
from app.infra.sqs.schemas import EventEnvelope
from app.utils.exceptions import IdempotencyCheckError
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def is_processed(event_id: str) -> bool:
    """Return True when this event_id has already been handled to completion."""
    try:
        async with get_engine().connect() as connection:
            result = await connection.execute(
                text("SELECT 1 FROM processed_events WHERE event_id = :event_id"),
                {"event_id": event_id},
            )
            return result.first() is not None
    except Exception as exc:
        raise IdempotencyCheckError(f"Idempotency check failed for {event_id}") from exc


async def mark_processed(envelope: EventEnvelope) -> None:
    """Record an event_id as handled, committing before the queue message is deleted."""
    try:
        async with get_engine().begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO processed_events (event_id, event_type, subject_id) "
                    "VALUES (:event_id, :event_type, :subject_id)"
                ),
                {
                    "event_id": envelope.event_id,
                    "event_type": envelope.event_type,
                    "subject_id": envelope.subject_id,
                },
            )
    except Exception as exc:
        raise IdempotencyCheckError(f"Failed to mark {envelope.event_id} processed") from exc
