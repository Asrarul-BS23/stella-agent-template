# stella-agent-template

Cookiecutter template for the STELLA small-agent projects — the layered, bounded-extraction shape
distilled from `crm-communication-summarizer`, `investor-email-triage`, `nav-variance-commentary`,
and `identifier-resolution-assistant`.

## Install & use

```bash
uv tool install cookiecutter          # or: pip install cookiecutter

# from D:\STELLA_AI
cookiecutter stella-agent-template

# non-interactive
cookiecutter stella-agent-template --no-input project_name="Trade Break Triage" pipeline_name=break_triage

# regenerate over a previous bake while iterating on the template
cookiecutter stella-agent-template --no-input -f -o /tmp/bake
```

## Prompts

| Variable | Default | Notes |
|---|---|---|
| `project_name` | NAV Variance Commentary | Everything else derives from this |
| `repo_slug` | derived kebab-case | The monorepo root |
| `api_slug` | `<repo_slug>-api` | Must end in `-api`; a UI later sits beside it as `<repo_slug>-ui` |
| `pipeline_name` | `triage` | snake_case; becomes `app/workers/<name>/` and the state class name |
| `llm_provider` | anthropic / openai / ollama | Only the selected adapter is generated |
| `llm_model` | `claude-opus-5` | Validated: a dotted or date-suffixed Claude ID is rejected |
| `dep_manager` | pip-tools / uv | pip-tools generates `.in` files; uv generates `uv.toml` + pyproject deps |
| `include_domain_layer` | no | Add `app/domain/` for deterministic, LLM-free business rules |
| `include_services_layer` | yes | `app/services/` clients for other systems |
| `include_sqs` | yes | Queue publisher, consumer, DLQ watcher, bootstrap |
| `include_db` | yes | MSSQL engine + idempotency dedup |
| `include_gdpr_worker` | yes | Erasure-event cascade worker |
| `include_eval_harness` | yes | `tests/eval/` labelled-sample scoring |
| `include_docker` | yes | Dockerfile + local compose stack |
| `include_bmad_docs` | yes | `bmad-docs/architecture/` pre-filled for this project |

## What it enforces

- **Pre-gen validation** aborts before writing anything on a bad slug, a non-identifier
  `pipeline_name`, or an invalid Anthropic model ID (`claude-haiku-4.5` and
  `claude-sonnet-4-5-20250929` are 404s — the hook catches both).
- **Post-gen pruning** deletes unselected layers and every non-selected provider adapter, seeds
  `.env` from `.env.example`, creates `logs/`, and runs `git init`.
- **Startup config validation** in the generated app: a missing prompt version or an unmapped
  taxonomy class fails the boot rather than defaulting silently.

## Maintaining the template

The bake test lives in `tests/`:

```bash
pip install pytest pytest-cookies
pytest tests
```

Bump this template rather than editing a generated project's structure and back-porting by hand —
a generated repo is a snapshot, not a live link.
