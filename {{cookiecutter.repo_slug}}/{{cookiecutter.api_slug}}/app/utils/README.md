# app/utils/

Cross-cutting helpers with no dependency on any other layer. Nothing here imports from `api/`,
`workers/`, `services/`, or `infra/`.

## What ships here

- `logging.py` — `get_logger()`, the single logging entry point
- `exceptions.py` — every custom exception in the app, in one module

## Rules

- Use the shared logger, never `print()`
- Pass context via `extra={...}`, not string interpolation
- `DEBUG` internal steps, `INFO` stage entry/exit, `WARNING` validation flags, `ERROR` failures
- Never log source content or subject-identifying detail at `INFO` or above — log the generated
  ID only
- Add a named exception per failure a caller needs to tell apart. A failure expected to happen
  sometimes deserves its own type, not a generic one.
