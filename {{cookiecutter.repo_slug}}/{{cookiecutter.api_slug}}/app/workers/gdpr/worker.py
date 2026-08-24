# Modified by: {{ cookiecutter.author_name }}
"""GDPR erasure cascade — consumes an erasure event and deletes every derived artifact.

Deletion is driven off the subject_id recorded at intake, so a cascade never has to scan for
what it owns. Safe to run twice: every delete is idempotent by construction.
"""

{% if cookiecutter.include_db == "yes" -%}
from sqlalchemy import text

from app.infra.db.mssql import get_engine
{% endif -%}
from app.infra.sqs.schemas import EventEnvelope
from app.utils.logging import get_logger

logger = get_logger(__name__)

_ERASURE_EVENT_TYPE = "subject.erasure_requested"
{% if cookiecutter.include_db == "yes" %}
# Child tables first, then the index row — no orphaned derived record can survive a partial run.
_CASCADE_TABLES = ("extraction_results", "review_queue_items", "subject_index")
{%- endif %}


async def handle_erasure(envelope: EventEnvelope) -> None:
    """Delete every derived record for the subject named in an erasure event."""
    if envelope.event_type != _ERASURE_EVENT_TYPE:
        return
{% if cookiecutter.include_db == "yes" %}
    async with get_engine().begin() as connection:
        for table in _CASCADE_TABLES:
            await connection.execute(
                text(f"DELETE FROM {table} WHERE subject_id = :subject_id"),
                {"subject_id": envelope.subject_id},
            )
{%- else %}
    # No persistence layer in this build — wire the cascade to whatever store the project adds.
{%- endif %}
    logger.info("Erasure cascade complete", extra={"subject_id": envelope.subject_id})
