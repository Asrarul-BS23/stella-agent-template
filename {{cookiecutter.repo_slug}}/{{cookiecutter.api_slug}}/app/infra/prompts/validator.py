# Modified by: {{ cookiecutter.author_name }}
"""Startup validation for the active prompt version — the app refuses to boot on a bad file."""

from app.infra.prompts.loader import KNOWN_TEMPLATES, _load_version_file
from app.utils.exceptions import InvalidPromptTemplateError
from app.utils.logging import get_logger

logger = get_logger(__name__)


def validate_prompt_file(version: str) -> None:
    """Raise if the active prompt version is missing a template or leaves one empty."""
    templates = _load_version_file(version)
    missing = [name for name in KNOWN_TEMPLATES if not templates.get(name, "").strip()]
    if missing:
        raise InvalidPromptTemplateError(
            f"Prompt version {version} is missing or has empty templates: {missing}"
        )
    logger.info("Prompt version validated", extra={"prompt_version": version})
