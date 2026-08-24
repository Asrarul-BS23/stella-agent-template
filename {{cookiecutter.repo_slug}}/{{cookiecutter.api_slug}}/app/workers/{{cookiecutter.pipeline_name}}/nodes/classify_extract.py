# Modified by: {{ cookiecutter.author_name }}
"""Pipeline node — the classification/extraction LLM call, and nothing else."""

from langchain_core.messages import HumanMessage

from app.core.config import get_settings
from app.infra.llm.factory import invoke_structured
from app.infra.prompts.loader import get_prompt_template
from app.schemas.{{ cookiecutter.pipeline_name }} import ExtractionResult
from app.utils.logging import get_logger
from app.workers.{{ cookiecutter.pipeline_name }}.state import {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State

logger = get_logger(__name__)


async def classify_extract(
    state: {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State,
) -> {{ cookiecutter.pipeline_name|replace('_', ' ')|title|replace(' ', '') }}State:
    """Run the extraction LLM call and populate the structured result on state."""
    settings = get_settings()
    prompt = get_prompt_template("classify_extract").format(source_text=state["source_text"])
    extraction = await invoke_structured(ExtractionResult, [HumanMessage(content=prompt)])

    logger.info(
        "Extraction complete",
        extra={
            "subject_id": state["subject_id"],
            "extraction_class": extraction.extraction_class,
            "confidence_score": extraction.confidence_score,
        },
    )
    return {
        **state,
        "prompt_version": settings.prompt_version,
        "extraction": extraction,
    }
