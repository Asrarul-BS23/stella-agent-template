# app/infra/

Infrastructure-level concerns. Everything that talks to a queue, a database, an LLM provider, or
the filesystem lives under here, one subpackage per concern.

Layers above call into `infra/`; `infra/` never calls back up.

| Subpackage | Owns |
|---|---|
| `llm/` | Provider factory + one adapter per provider |
| `prompts/` | Versioned prompt loading and startup validation |
| `sqs/` | Queue publish/consume, DLQ handling, idempotency |
| `db/` | All database access, one module per table or concern |
