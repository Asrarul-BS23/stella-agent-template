# app/infra/db/

All database access for the whole app. No raw SQL and no driver call lives outside this package.

## What belongs here

- The engine/session factory, built once per process from `Settings`
- One module per table or concern, named after the entity it reads and writes. Methods are verbs:
  `get_by_identifier`, `insert_mapping`.
- The idempotency dedup table keyed on `event_id`

## Rules

- Every call is async
- A failure raises a named exception from `app/utils/exceptions.py`
- Schema changes go through a checked-in DDL script under `scripts/` — never an ad-hoc,
  unrecorded change
- Use a SQL login when `MSSQL_USER` is set; fall back to trusted_connection otherwise. A Linux
  container has no Windows identity to present for integrated auth.
