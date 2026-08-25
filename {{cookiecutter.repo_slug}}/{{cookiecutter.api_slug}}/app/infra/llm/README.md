# app/infra/llm/

The provider factory and its adapters. The rest of the app asks for a structured result; only
this package knows which provider answers.

## What belongs here

- `factory.py` — a name → builder registry, plus the invocation helper that binds a Pydantic
  schema and applies the retry policy
- `providers/<name>_provider.py` — one adapter per provider, each exposing `build_chat_model()`.
  The template generates only the selected provider's file.

## Rules

- Adding a provider is one adapter file plus one registry entry — no pipeline code changes
- The active provider and model come from `Settings`, so a swap is a `.env` change
- Structured output is a Pydantic schema, never a parsed string
- A deterministic misconfiguration (missing API key, unknown provider) raises immediately rather
  than consuming retries — waiting will not fix it
- Retryable failures follow an explicit retry-then-fail policy, never swallowed silently

## Claude specifics

Set depth of reasoning with `effort` (`low` … `max`), never a fixed thinking-token budget:
current Claude models reject `budget_tokens` with a 400. Use `thinking={"type": "adaptive"}`.

Model IDs are exact and hyphenated — `claude-opus-5`, `claude-sonnet-5`, `claude-haiku-4-5`. A
dotted or date-suffixed ID is a 404.
