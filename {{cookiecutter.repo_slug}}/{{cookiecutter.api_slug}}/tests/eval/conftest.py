# Modified by: {{ cookiecutter.author_name }}
"""Fixtures scoped to the eval suite."""

from typing import Any

import pytest

from tests.eval.loader import load_samples


@pytest.fixture(scope="session")
def samples() -> list[dict[str, Any]]:
    """The full labelled sample set, loaded once per session."""
    return load_samples()
