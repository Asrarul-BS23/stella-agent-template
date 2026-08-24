# Modified by: {{ cookiecutter.author_name }}
"""The event envelope every queue message uses — consumers subscribe by type, never by producer."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class EventEnvelope(BaseModel):
    """Typed queue message. event_id is the idempotency key for the whole pipeline."""

    event_type: str
    event_id: str
    subject_id: str
    correlation_id: Optional[str] = None
    timestamp: datetime
    data: dict[str, Any] = Field(default_factory=dict)
