# Modified by: {{ cookiecutter.author_name }}
"""App entrypoint — startup validation, route registration, and the background consumer lifespan.

Startup fails loudly on missing or malformed config. A silent fallback to a default would mask
a real gap in a business-owned mapping.
"""

{% if cookiecutter.include_sqs == "yes" -%}
import asyncio
{% endif -%}
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.health import router as health_router
from app.api.{{ cookiecutter.pipeline_name }} import router as {{ cookiecutter.pipeline_name }}_router
from app.core.config import get_settings
from app.core.yaml_config import require_keys
from app.infra.prompts.validator import validate_prompt_file
{%- if cookiecutter.include_sqs == "yes" %}
from app.infra.sqs.consumer import consume_queue
from app.infra.sqs.dlq_watcher import watch_dlq
from app.infra.sqs.queue_setup import bootstrap_queues
{%- endif %}
{%- if cookiecutter.include_db == "yes" %}
from app.infra.db.idempotency import is_processed, mark_processed
{%- endif %}
from app.schemas import APIResponse
from app.utils.exceptions import ConfigError
from app.utils.logging import get_logger
{%- if cookiecutter.include_sqs == "yes" %}
from app.workers.{{ cookiecutter.pipeline_name }}.handler import dispatch_event
{%- endif %}

logger = get_logger(__name__)


def _validate_startup_config() -> None:
    """Validate every business-owned config file and the active prompt version, or refuse to boot."""
    settings = get_settings()
    validate_prompt_file(settings.prompt_version)
    require_keys("routing_map", "classes")
    logger.info("Startup configuration validated")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Validate config, then start and cleanly stop the background consumers."""
    _validate_startup_config()
{%- if cookiecutter.include_sqs == "yes" %}
    settings = get_settings()
    await bootstrap_queues()
    consumer = asyncio.create_task(
        consume_queue(
            settings.sqs_queue_url,
            dispatch_event,
{%- if cookiecutter.include_db == "yes" %}
            is_processed=is_processed,
            mark_processed=mark_processed,
{%- endif %}
        )
    )
    dlq_watcher = asyncio.create_task(watch_dlq())
    logger.info("Queue consumer and DLQ watcher started")
    try:
        yield
    finally:
        for task in (consumer, dlq_watcher):
            task.cancel()
        for task in (consumer, dlq_watcher):
            try:
                await task
            except asyncio.CancelledError:
                pass
        logger.info("Queue consumer and DLQ watcher stopped")
{%- else %}
    yield
{%- endif %}


app = FastAPI(title="{{ cookiecutter.project_name }}", lifespan=lifespan)
app.include_router(health_router)
app.include_router({{ cookiecutter.pipeline_name }}_router)


@app.exception_handler(RequestValidationError)
async def _validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return an APIResponse-wrapped body instead of FastAPI's default error shape."""
    return JSONResponse(
        status_code=422,
        content=APIResponse(
            status="error", message="Validation failed", data=jsonable_encoder(exc.errors())
        ).model_dump(mode="json"),
    )


@app.exception_handler(ConfigError)
async def _config_error_handler(request: Request, exc: ConfigError) -> JSONResponse:
    """Surface a configuration failure as a 500 with a named cause, never a bare string."""
    return JSONResponse(
        status_code=500,
        content=APIResponse(status="error", message=str(exc), data=None).model_dump(mode="json"),
    )
