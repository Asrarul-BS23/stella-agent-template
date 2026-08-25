# app/services/

Thin clients for systems this app talks to but does not own — an audit service, a CRM, an
address book, a review queue.

## What belongs here

One package per system, each exposing the operations this app actually uses. The HTTP or SDK
contract of that system is known here and nowhere else.

## Rules

- All calls are async, with an explicit timeout
- A failure raises a named exception from `app/utils/exceptions.py` — never a silent `None`
- Nothing here contains business logic; a client translates a call and returns a model
- If the system later moves (in-process → HTTP, or the reverse), only this package changes
