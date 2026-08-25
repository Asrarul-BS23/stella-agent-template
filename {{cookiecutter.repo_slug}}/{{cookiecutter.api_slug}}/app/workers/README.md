# app/workers/

Pipeline orchestration. The business logic lives here.

## What belongs here

One package per pipeline, plus one per background consumer:

```
workers/
├── {{ cookiecutter.pipeline_name }}/
│   ├── graph.py     the ONLY place graph wiring exists — nodes and edges
│   ├── handler.py   entry point: build initial state, invoke the graph
│   ├── state.py     the single TypedDict threaded through every node
│   └── nodes/       one file per pipeline step
└── gdpr/            erasure-event consumer, cascades deletes to derived records
```

## Rules

- Each node is a pure function of the shared state — state in, state out, no hidden global state
- Nodes never call each other directly. Graph wiring lives in exactly one file.
- A conditional branch is graph routing logic, not an `if` buried inside an unrelated node
- A new step is a new node plus an edge — never a second responsibility added to an existing node
- One `TypedDict` carries state between steps. Add a field to it rather than inventing a side channel.
- Nothing here executes an outbound action. The LLM proposes; an operator confirms.

## The GDPR cascade

Drive deletion off the subject ID recorded at intake so the cascade never has to scan for what it
owns. Delete child records before the index row — a partial run must not leave an orphan. Every
delete must be safe to run twice: the event may be redelivered.
