# Modified by: {{ cookiecutter.author_name }}
"""Startup validation for the active prompt version — the app refuses to boot on a bad file."""


def validate_prompt_file(version: str) -> None:
    """Raise if the active prompt version is missing a template or leaves one empty."""
    raise NotImplementedError
