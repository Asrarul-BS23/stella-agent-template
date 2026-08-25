# app/domain/

Deterministic business rules. Plain Python, no I/O, no LLM.

## What belongs here

Candidate generation, scoring, matching, conflict rules, and any cap applied to a model's own
confidence. One module per rule family, named for the domain concept.

## Rules

- **This layer never imports `app/infra/llm/`.** It must be callable and unit-testable with no
  LLM present. Sequencing deterministic work into an LLM call is `app/workers/`'s job.
- Reach the database only through `app/infra/db/` — never a driver call or raw SQL inline
- Functions here are pure: same inputs, same outputs, no side effects
