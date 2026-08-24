# Modified by: {{ cookiecutter.author_name }}
"""Queue producer — the only place an event envelope is serialised onto the bus."""

from aiobotocore.session import get_session

from app.core.config import get_settings
from app.infra.sqs.schemas import EventEnvelope
from app.utils.exceptions import EventPublishError
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def publish_event(envelope: EventEnvelope, queue_url: str | None = None) -> None:
    """Publish one event envelope to the configured queue."""
    settings = get_settings()
    target = queue_url or settings.sqs_queue_url
    session = get_session()
    try:
        async with session.create_client("sqs", region_name=settings.aws_region) as client:
            await client.send_message(
                QueueUrl=target, MessageBody=envelope.model_dump_json()
            )
    except Exception as exc:
        raise EventPublishError(f"Failed to publish {envelope.event_type}") from exc
    logger.info(
        "Event published",
        extra={"event_type": envelope.event_type, "event_id": envelope.event_id},
    )
