# app/infra/prompts/

Versioned prompt templates and the loader that resolves them.

## Layout

```
prompts/
├── loader.py       resolves the active version, returns one named template
├── validator.py    startup check — the app refuses to boot on a bad file
└── versions/
    ├── v1.0.0.yaml
    └── v1.1.0.yaml
```

Each version file holds one key per distinct LLM call in the pipeline. Two calls are never merged
into one prompt.

## Rules

- Bump the file rather than editing one in place. Record in the header what changed and why.
- The active version comes from `PROMPT_VERSION` and is logged on every run, so any output traces
  back to the exact prompt that produced it
- `validator.py` runs at startup: a missing or empty template fails the boot
- Re-run the eval harness after every version bump and record the numbers against that version
