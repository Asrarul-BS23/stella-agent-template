# Modified by: {{ cookiecutter.author_name }}
"""Loader for business-owned YAML config under config/ — validated at startup, never at call time."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from app.utils.exceptions import InvalidYamlConfigError, YamlConfigNotFoundError

_CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@lru_cache
def load_yaml_config(name: str) -> dict[str, Any]:
    """Parse and cache config/<name>.yaml, keyed by name."""
    path = _CONFIG_DIR / f"{name}.yaml"
    if not path.exists():
        raise YamlConfigNotFoundError(f"Config file not found: {path}")
    try:
        parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise InvalidYamlConfigError(f"Config file is malformed YAML: {path}") from exc
    if not isinstance(parsed, dict):
        raise InvalidYamlConfigError(f"Config file must contain a mapping at the top level: {path}")
    return parsed


def require_keys(name: str, *keys: str) -> dict[str, Any]:
    """Return a config mapping, raising if any required key is absent — called on startup."""
    config = load_yaml_config(name)
    missing = [key for key in keys if key not in config]
    if missing:
        raise InvalidYamlConfigError(f"config/{name}.yaml is missing required keys: {missing}")
    return config
