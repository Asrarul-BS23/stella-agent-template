# Modified by: {{ cookiecutter.author_name }}
"""Health route — the only endpoint that exists before this project's real surface is designed."""

from fastapi import APIRouter

from app.schemas import APIResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=APIResponse[None])
async def health() -> APIResponse[None]:
    """Report that the process is up and its startup validation passed."""
    return APIResponse(status="success", message="OK", data=None)
