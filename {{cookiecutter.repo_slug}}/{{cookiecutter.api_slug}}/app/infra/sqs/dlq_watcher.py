# Modified by: {{ cookiecutter.author_name }}
"""Dead-letter watcher — surfaces poison messages instead of letting them rot silently."""

import asyncio

from aiobotocore.session import get_session

from app.core.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_POLL_SECONDS = 60


async def watch_dlq() -> None:
    """Log the depth of the dead-letter queue on a slow loop."""
    settings = get_settings()
    session = get_session()
    async with session.create_client("sqs", region_name=settings.aws_region) as client:
        while True:
            try:
                attributes = await client.get_queue_attributes(
                    QueueUrl=settings.sqs_dlq_url,
                    AttributeNames=["ApproximateNumberOfMessages"],
                )
                depth = int(attributes["Attributes"]["ApproximateNumberOfMessages"])
                if depth:
                    logger.warning("Dead-letter queue is not empty", extra={"depth": depth})
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.error("DLQ inspection failed", extra={"error": str(exc)})
            await asyncio.sleep(_POLL_SECONDS)
