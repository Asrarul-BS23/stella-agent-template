# app/api/

HTTP routes only. No business logic in this layer — a route parses its request, calls into
`app/workers/`, and shapes the response.

## What belongs here

- One module per route group, named after the resource (`{{ cookiecutter.pipeline_name }}.py`, `webhooks.py`)
- `health.py` ships with the template and is the reference for the response shape

## Rules

- Every endpoint is `async def`
- Every endpoint returns `APIResponse[T]` from `app/schemas/response.py` — never a raw dict or a
  bare model, so error and success bodies always have the same shape
- Request and response bodies are Pydantic models declared in this file or in `app/schemas/`
- Register each router in `app/main.py`
