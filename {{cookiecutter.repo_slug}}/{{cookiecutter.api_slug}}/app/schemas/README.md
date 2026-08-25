# app/schemas/

Shared Pydantic contracts — the only shapes that cross a layer boundary.

## What ships here

- `response.py` — `APIResponse[T]`, the envelope every endpoint returns

## What belongs here

One module per domain concept: the pipeline's structured-output schema, event payload shapes,
anything two layers both need to name.

For an extraction pipeline, keep this shape: a closed `Literal` class, a confidence score, the
extracted entities (each nullable), and one evidence line per claim so the validator has
something deterministic to check.

## Rules

- **No logic here** — only models, so a shape change is one edit rather than many
- A closed set of values is a `Literal` type, never a free string
- No raw `dict` crosses a layer boundary, whether it is an event payload, an LLM structured
  output, or a service-client call
