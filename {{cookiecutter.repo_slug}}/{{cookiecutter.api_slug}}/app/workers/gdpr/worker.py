# Modified by: {{ cookiecutter.author_name }}
"""GDPR erasure cascade — consumes an erasure event and deletes every derived artifact.

Drive deletion off the subject_id recorded at intake so the cascade never has to scan for what it
owns. Delete child records before the index row: a partial run must not leave an orphan. Every
delete must be idempotent — the event may be redelivered.
"""

from app.infra.sqs.schemas import EventEnvelope

_ERASURE_EVENT_TYPE = "subject.erasure_requested"


async def handle_erasure(envelope: EventEnvelope) -> None:
    """Delete every derived record for the subject named in an erasure event."""
    raise NotImplementedError
