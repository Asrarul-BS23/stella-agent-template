# Modified by: {{ cookiecutter.author_name }}
"""Shared response envelope — every endpoint returns this, never a raw dict or bare model."""

from typing import Generic, Literal, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Generic response wrapper with a status, message, and typed payload."""

    status: Literal["success", "error"]
    message: str
    data: Optional[T] = None
