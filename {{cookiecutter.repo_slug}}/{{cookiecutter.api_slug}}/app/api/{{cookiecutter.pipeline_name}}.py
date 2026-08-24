# Modified by: {{ cookiecutter.author_name }}
"""HTTP surface for the {{ cookiecutter.pipeline_name }} pipeline — routes only, no business logic."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.schemas import APIResponse, ExtractionResult
from app.workers.{{ cookiecutter.pipeline_name }}.handler import run_pipeline

router = APIRouter(prefix="/{{ cookiecutter.pipeline_name }}", tags=["{{ cookiecutter.pipeline_name }}"])


class RunRequest(BaseModel):
    """Inbound request body — a raw dict never crosses this boundary."""

    subject_id: str
    source_text: str


class RunResponse(BaseModel):
    """What a caller gets back: the extraction, its validation verdict, and where it was routed."""

    subject_id: str
    extraction: ExtractionResult | None
    validation_errors: list[str]
    routed_to: str | None
    requires_human_review: bool


@router.post("/run", response_model=APIResponse[RunResponse])
async def run(request: RunRequest) -> APIResponse[RunResponse]:
    """Run the pipeline synchronously over one input — useful for local testing and evals."""
    final = await run_pipeline(request.subject_id, request.source_text)
    return APIResponse(
        status="success",
        message="Pipeline complete",
        data=RunResponse(
            subject_id=final["subject_id"],
            extraction=final["extraction"],
            validation_errors=final["validation_errors"],
            routed_to=final["routed_to"],
            requires_human_review=final["requires_human_review"],
        ),
    )
