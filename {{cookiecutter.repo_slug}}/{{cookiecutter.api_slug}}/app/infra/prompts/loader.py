# Modified by: {{ cookiecutter.author_name }}
"""Versioned prompt loader — resolves the active version and returns one named template."""

from functools import lru_cache
from pathlib import Path

import yaml

from app.core.config import get_settings
from app.utils.exceptions import InvalidPromptTemplateError, PromptVersionNotFoundError

_VERSIONS_DIR = Path(__file__).parent / "versions"

# One key per distinct LLM call in the pipeline. Two calls are never merged into one prompt.
KNOWN_TEMPLATES = ("classify_extract",)


@lru_cache
def _load_version_file(version: str) -> dict[str, str]:
    """Parse and cache the versioned prompt YAML file, keyed by version string."""
    path = _VERSIONS_DIR / f"v{version}.yaml"
    if not path.exists():
        raise PromptVersionNotFoundError(f"Prompt version file not found: {path}")
    try:
        parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise InvalidPromptTemplateError(f"Prompt version file is malformed YAML: {path}") from exc
    if not isinstance(parsed, dict):
        raise InvalidPromptTemplateError(f"Prompt version file must be a mapping: {path}")
    return parsed


def get_prompt_template(name: str) -> str:
    """Return the active version's template for one named LLM call."""
    if name not in KNOWN_TEMPLATES:
        raise InvalidPromptTemplateError(f"Unknown prompt template: {name}")
    return _load_version_file(get_settings().prompt_version)[name]
