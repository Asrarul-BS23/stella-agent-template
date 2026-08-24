# Modified by: {{ cookiecutter.author_name }}
"""App entrypoint — startup validation, route registration, background task lifespan.

Startup fails loudly on missing or malformed config. A silent fallback to a default would mask a
real gap in a business-owned mapping.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.health import router as health_router
from app.api.{{ cookiecutter.pipeline_name }} import router as {{ cookiecutter.pipeline_name }}_router
from app.core.yaml_config import require_keys
from app.schemas import APIResponse
from app.utils.exceptions import ConfigError
from app.utils.logging import get_logger

logger = get_logger(__name__)


def _validate_startup_config() -> None:
    """Validate every business-owned config file, or refuse to boot.

    Add a `require_keys` call here for each new file under config/, and call
    `validate_prompt_file(settings.prompt_version)` once the prompt loader is implemented.
    """
    require_keys("routing_map", "classes")
    logger.info("Startup configuration validated")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Validate config, then start and cleanly stop any background task this app owns."""
    _validate_startup_config()
{%- if cookiecutter.include_sqs == "yes" %}
    # Start the queue consumer and DLQ watcher here once app/infra/sqs is implemented:
    #   task = asyncio.create_task(consume_queue(settings.sqs_queue_url, dispatch_event, ...))
    # Cancel and await every task in the finally block so shutdown stays clean.
{%- endif %}
    yield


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
