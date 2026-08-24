# Modified by: {{ cookiecutter.author_name }}
"""Idempotent local queue bootstrap — creates the main queue and its DLQ redrive policy."""

import json

from aiobotocore.session import get_session

from app.core.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def bootstrap_queues() -> None:
    """Create the main queue and DLQ if absent and wire the redrive policy between them."""
    settings = get_settings()
    session = get_session()
    main_name = settings.sqs_queue_url.rsplit("/", 1)[-1]
    dlq_name = settings.sqs_dlq_url.rsplit("/", 1)[-1]

    async with session.create_client("sqs", region_name=settings.aws_region) as client:
        dlq = await client.create_queue(QueueName=dlq_name)
        dlq_attributes = await client.get_queue_attributes(
            QueueUrl=dlq["QueueUrl"], AttributeNames=["QueueArn"]
        )
        redrive = {
            "deadLetterTargetArn": dlq_attributes["Attributes"]["QueueArn"],
            "maxReceiveCount": str(settings.sqs_max_receive_count),
        }
        await client.create_queue(
            QueueName=main_name, Attributes={"RedrivePolicy": json.dumps(redrive)}
        )
    logger.info("Queues bootstrapped", extra={"queue": main_name, "dlq": dlq_name})
