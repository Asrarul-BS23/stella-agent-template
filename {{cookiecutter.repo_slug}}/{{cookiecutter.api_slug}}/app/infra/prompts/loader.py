# Modified by: {{ cookiecutter.author_name }}
"""Versioned prompt loader — resolves the active version and returns one named template.

Bump the version file rather than editing one in place. The active version is recorded on every
run, so any output traces back to the exact prompt that produced it.
"""

from pathlib import Path

_VERSIONS_DIR = Path(__file__).parent / "versions"

# One key per distinct LLM call in the pipeline. Two calls are never merged into one prompt.
KNOWN_TEMPLATES = ("classify_extract",)


def get_prompt_template(name: str) -> str:
    """Return the active version's template for one named LLM call."""
    raise NotImplementedError
