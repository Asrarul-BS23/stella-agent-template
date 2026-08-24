"""Validate the answers before a single file is written — a non-zero exit aborts generation."""

import re
import sys

REPO_SLUG = "{{ cookiecutter.repo_slug }}"
API_SLUG = "{{ cookiecutter.api_slug }}"
PIPELINE = "{{ cookiecutter.pipeline_name }}"
MODEL = "{{ cookiecutter.llm_model }}"
PROVIDER = "{{ cookiecutter.llm_provider }}"

SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
IDENT_RE = re.compile(r"^[a-z][a-z0-9_]*$")

# Valid Anthropic API model IDs are hyphenated and carry no dotted version and no date suffix.
# "claude-haiku-4.5" or "claude-sonnet-4-5-20250929" are 404s, not models.
BAD_ANTHROPIC_MODEL = re.compile(r"^claude-.*(\d\.\d|-\d{8})")

errors = []

if not SLUG_RE.match(REPO_SLUG):
    errors.append(f"repo_slug '{REPO_SLUG}' must be lowercase kebab-case (a-z, 0-9, single hyphens).")

if not SLUG_RE.match(API_SLUG):
    errors.append(f"api_slug '{API_SLUG}' must be lowercase kebab-case.")

if not API_SLUG.endswith("-api"):
    errors.append(f"api_slug '{API_SLUG}' must end with '-api' — the repo root holds the API plus a future UI.")

if not IDENT_RE.match(PIPELINE):
    errors.append(f"pipeline_name '{PIPELINE}' must be a valid Python identifier in snake_case — it becomes a package name.")

if PROVIDER == "anthropic" and BAD_ANTHROPIC_MODEL.match(MODEL):
    errors.append(
        f"llm_model '{MODEL}' is not a valid Anthropic model ID. Use hyphenated IDs with no dots and "
        "no date suffix, e.g. claude-opus-5, claude-sonnet-5, claude-haiku-4-5."
    )

if errors:
    for error in errors:
        sys.stderr.write(f"ERROR: {error}\n")
    sys.exit(1)
