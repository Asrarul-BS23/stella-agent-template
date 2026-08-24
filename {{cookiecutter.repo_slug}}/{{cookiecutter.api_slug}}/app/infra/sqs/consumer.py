# Modified by: {{ cookiecutter.author_name }}
"""Long-poll consumer. A message is deleted only after the handler commits successfully.

A crash between handling and deletion means redelivery, so every handler must be safe to run
twice on the same event_id — that is what the idempotency gate is for.
"""

import asyncio
from collections.abc import Awaitable, Callable

from aiobotocore.session import get_session

from app.core.config import get_settings
from app.infra.sqs.schemas import EventEnvelope
from app.utils.logging import get_logger

logger = get_logger(__name__)

_WAIT_TIME_SECONDS = 20
_MAX_MESSAGES = 10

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
    settings = get_settings()
    session = get_session()
    async with session.create_client("sqs", region_name=settings.aws_region) as client:
        while True:
            try:
                response = await client.receive_message(
                    QueueUrl=queue_url,
                    MaxNumberOfMessages=_MAX_MESSAGES,
                    WaitTimeSeconds=_WAIT_TIME_SECONDS,
                )
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.error("Queue receive failed", extra={"error": str(exc)})
                await asyncio.sleep(_WAIT_TIME_SECONDS)
                continue

            for message in response.get("Messages", []):
                envelope = EventEnvelope.model_validate_json(message["Body"])
                if is_processed is not None and await is_processed(envelope.event_id):
                    logger.info(
                        "Duplicate event skipped", extra={"event_id": envelope.event_id}
                    )
                else:
                    try:
                        await handler(envelope)
                    except Exception as exc:
                        # Leave the message on the queue — SQS redelivers, then routes to the DLQ.
                        logger.error(
                            "Handler failed — leaving message for redelivery",
                            extra={"event_id": envelope.event_id, "error": str(exc)},
                        )
                        continue
                    if mark_processed is not None:
                        await mark_processed(envelope)

                await client.delete_message(
                    QueueUrl=queue_url, ReceiptHandle=message["ReceiptHandle"]
                )
