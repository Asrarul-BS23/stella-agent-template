# app/infra/sqs/

The event bus: publish, consume, dead-letter handling, and queue bootstrap.

## What belongs here

- `schemas.py` — the typed event envelope. `event_type`, `event_id` (the idempotency key),
  the subject ID, a timestamp, and a `data` payload.
- `publisher.py` — the only place an envelope is serialised onto the bus
- `consumer.py` — the long-poll loop
- `dlq_watcher.py` — surfaces poison messages instead of letting them rot silently
- `queue_setup.py` — idempotent local bootstrap of the queue and its DLQ redrive policy

## Rules

- **A message is deleted only after its handler commits.** A crash in between means redelivery,
  so every handler must be safe to run twice on the same `event_id` — that is what the
  idempotency gate in `app/infra/db/` is for.
- A handler that raises leaves its message on the queue, so SQS can redeliver and eventually
  route it to the DLQ. Never delete on failure.
- Event names are dot-notation: `{{ cookiecutter.pipeline_name }}.requested`, `subject.erasure_requested`
- Consumers subscribe by event type, never by which component produced the event
