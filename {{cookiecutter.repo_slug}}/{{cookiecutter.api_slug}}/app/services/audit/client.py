# Modified by: {{ cookiecutter.author_name }}
"""Thin async client for the Audit Service — the only place its HTTP contract is known."""

from typing import Any

import httpx

from app.core.config import get_settings
from app.utils.exceptions import AuditClientError
from app.utils.logging import get_logger

logger = get_logger(__name__)

_TIMEOUT_SECONDS = 10.0


async def record_audit_event(event_name: str, subject_id: str, payload: dict[str, Any]) -> None:
    """Write one audit entry, raising a named error rather than failing silently."""
    settings = get_settings()
    body = {"event_name": event_name, "subject_id": subject_id, "payload": payload}
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT_SECONDS) as client:
            response = await client.post(f"{settings.audit_service_url}/events", json=body)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AuditClientError(f"Audit write failed for {event_name}") from exc
    logger.info("Audit event recorded", extra={"event_name": event_name, "subject_id": subject_id})
