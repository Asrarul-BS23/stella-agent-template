# config/

**Only business-owned mappings live here** — values the business decides, not engineering.
`routing_map.yaml` is the example: which taxonomy class goes to which destination queue.

Every file here is validated at startup by `app/main.py:_validate_startup_config`. A missing key
fails the boot rather than falling back to a default that would mask a real gap.

## What does NOT belong here

LLM provider, model, effort, prompt version, thresholds, and connection targets. Those are
engineering config and live in `.env`, read through `app/core/config.py` — the single source of
truth. A second YAML copy of them drifts silently: in `crm-communication-summariser`,
`config/llm.yaml` named `anthropic`/`claude-sonnet-5` as the primary while `.env` said `openai`,
and nothing in the code read the YAML at all.

If a non-engineer ever needs to change a model, add it to `.env` and document it — do not
reintroduce a parallel YAML.
