# Modified by: {{ cookiecutter.author_name }}
"""Long-poll consumer.

Invariant to preserve when implementing: a message is deleted only after its handler commits.
A crash in between means redelivery, so every handler must be safe to run twice on the same
event_id — that is what the idempotency gate is for. A handler that raises must leave the message
on the queue so SQS can redeliver it and eventually route it to the DLQ.
"""

from collections.abc import Awaitable, Callable

from app.infra.sqs.schemas import EventEnvelope

Handler = Callable[[EventEnvelope], Awaitable[None]]
ProcessedCheck = Callable[[str], Awaitable[bool]]
ProcessedMark = Callable[[EventEnvelope], Awaitable[None]]


async def consume_queue(
    queue_url: str,
    handler: Handler,
    *,
    is_processed: ProcessedCheck | None = None,
    mark_processed: ProcessedMark | None = None,
) -> None:
    """Poll the queue forever, dispatching each message to the handler exactly once."""
    raise NotImplementedError
