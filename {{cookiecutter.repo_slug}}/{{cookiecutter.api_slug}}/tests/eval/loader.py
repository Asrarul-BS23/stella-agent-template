# Modified by: {{ cookiecutter.author_name }}
"""Loads the labelled sample set off disk — one JSON file per case."""

import json
from pathlib import Path
from typing import Any

_SAMPLES_DIR = Path(__file__).parent / "samples"


def load_samples() -> list[dict[str, Any]]:
    """Return every labelled sample, sorted by filename for a stable report order."""
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(_SAMPLES_DIR.glob("sample_*.json"))
    ]
