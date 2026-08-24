# Modified by: {{ cookiecutter.author_name }}
"""Thin async client for the Audit Service — the only place its HTTP contract is known."""

from typing import Any


async def record_audit_event(event_name: str, subject_id: str, payload: dict[str, Any]) -> None:
    """Write one audit entry, raising a named error rather than failing silently."""
    raise NotImplementedError
