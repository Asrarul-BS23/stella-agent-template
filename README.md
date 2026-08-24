# stella-agent-template

Cookiecutter template for STELLA small-agent projects. Generates the layered,
bounded-extraction service shape distilled from `crm-communication-summariser`,
`investor-email-triage`, `nav-variance-commentary`, and `identifier-resolution-assistant`.

Every project generated from this template starts with the same layer boundaries, the same
prompt-versioning scheme, the same startup config validation, and the same test layout — so
moving between our agent projects means no relearning.

---

## Prerequisites

Python 3.11+ and `pip`. Install cookiecutter once, globally:

```bash
pip install --user cookiecutter
```

Check it resolved:

```bash
cookiecutter --version
```

> If `cookiecutter` is not found after installing with `--user`, your Python user scripts
> directory is not on `PATH`. On Windows that is `%APPDATA%\Python\Python311\Scripts`; on
> macOS/Linux it is `~/.local/bin`. Add it to `PATH`, or invoke the module directly with
> `python -m cookiecutter` — every command below works with that prefix too.

---

## Generate a new project

```bash
cookiecutter gh:stella-international/stella-agent-template
```

Cookiecutter prompts for each value; press Enter to accept a default. It clones the template to
`~/.cookiecutters/stella-agent-template` on first use, so later runs are offline and instant.

Run it from the directory the new project should appear in — cookiecutter creates the project
folder in your current working directory, not inside a clone of this template.

### Non-interactive

```bash
cookiecutter gh:stella-international/stella-agent-template --no-input \
    project_name="Trade Break Triage" \
    pipeline_name=break_triage \
    include_domain_layer=yes
```

### Other useful invocations

```bash
# reuse the answers you gave last time
cookiecutter gh:stella-international/stella-agent-template --replay

# pin a released version of the template instead of whatever main holds
cookiecutter gh:stella-international/stella-agent-template --checkout v1.0

# generate somewhere other than the current directory
cookiecutter gh:stella-international/stella-agent-template -o ../projects
```

If cookiecutter says the template is already cloned and asks whether to re-download, answer
**yes** — otherwise you generate from a stale copy of this repo.

---

## Prompts

| Variable | Default | Notes |
|---|---|---|
| `project_name` | NAV Variance Commentary | The human name; everything else derives from it |
| `repo_slug` | derived kebab-case | The monorepo root directory |
| `api_slug` | `<repo_slug>-api` | Must end in `-api`. A UI later sits beside it as `<repo_slug>-ui` |
| `description` | one line | Goes into `pyproject.toml` and both READMEs |
| `author_name` | Asrarul Hoque | **Change this to your own name** — it becomes the `# Modified by:` header on every generated file |
| `python_version` | 3.11 | Drives `requires-python`, the ruff target, and the Docker base image |
| `pipeline_name` | `triage` | snake_case. Becomes `app/workers/<name>/`, `app/schemas/<name>.py`, the route prefix, and the state class name (`triage` → `TriageState`) |
| `llm_provider` | anthropic / openai / ollama | Only the selected adapter is generated |
| `llm_model` | `claude-opus-5` | Validated — a dotted or date-suffixed Claude ID is rejected |
| `include_domain_layer` | no | `app/domain/` for deterministic, LLM-free business rules |
| `include_services_layer` | yes | `app/services/` clients for other systems |
| `include_sqs` | yes | Publisher, consumer, DLQ watcher, queue bootstrap |
| `include_db` | yes | MSSQL async engine + idempotency dedup |
| `include_gdpr_worker` | yes | Erasure-event cascade worker |
| `include_eval_harness` | yes | `tests/eval/` labelled-sample scoring |
| `include_docker` | yes | Dockerfile + local compose stack |
| `include_bmad_docs` | yes | `bmad-docs/architecture/` pre-filled for this project |

Answering `no` to an `include_*` prompt deletes that layer entirely — no dead code and no
commented-out blocks are left behind.

---

## What you get

```
trade-break-triage/
├── bmad-docs/architecture/     project-structure, coding-standards, tech-stack — pre-filled
└── trade-break-triage-api/
    ├── app/
    │   ├── api/                HTTP routes only
    │   ├── core/               config.py (the only reader of env vars) + yaml_config.py
    │   ├── workers/            the LangGraph pipeline, one file per node
    │   ├── services/           clients for other systems
    │   ├── infra/              llm/ prompts/ sqs/ db/
    │   ├── schemas/            shared Pydantic contracts
    │   └── utils/              logging, exceptions
    ├── config/                 business-owned mappings only, validated at startup
    ├── tests/                  unit / integration / eval
    ├── requirements.in → .txt
    └── run.py
```

**This is scaffolding, not a starter app.** You get the structure, the boundaries, and the
plumbing that is identical in every one of our projects — the settings object, the logger, the
response envelope, the app factory with startup config validation, the YAML config loader, and
the graph wiring. Everything project-specific is a stub: a module docstring stating what belongs
in the file and which boundary it must respect, a real signature, and `raise NotImplementedError`.

So `app/infra/sqs/consumer.py` exists and documents the delete-after-commit invariant, but does
not ship a poll loop. `app/infra/llm/providers/<provider>.py` exists and checks its API key, but
does not choose your model parameters. The prompt version file exists with the right shape and a
placeholder body. Nothing pretends to be a working pipeline you then have to unpick.

What runs immediately on a fresh generation: `pytest` (4 scaffolding smoke tests — settings load,
startup validation passes, `/health` answers, the graph compiles), `ruff check .`, and
`mypy app` under `--strict`. All three are clean, so the first thing you add is measured against
a green baseline.

Each generated project's own README covers its setup, how to add a dependency, and how to run
its tests.

---

## What the template enforces

**Before writing anything**, the pre-generation hook aborts on:

- a `repo_slug` or `api_slug` that is not lowercase kebab-case
- an `api_slug` that does not end in `-api`
- a `pipeline_name` that is not a valid snake_case Python identifier
- an invalid Anthropic model ID — `claude-haiku-4.5` and `claude-sonnet-4-5-20250929` are both
  404s at the API, and both are caught here rather than at runtime

**After generating**, the post-generation hook prunes unselected layers and every non-selected
provider adapter, seeds `.env` from `.env.example`, creates `logs/`, and runs `git init`.

**At the generated app's startup**, `app/main.py` validates the active prompt version and every
business-owned config file. A missing prompt template or an unmapped taxonomy class fails the
boot instead of falling back to a default that would mask a real gap.

**Conventions baked into the generated code**, all documented in the generated
`bmad-docs/architecture/coding-standards.md`:

- No raw `dict` crosses a layer boundary — every shape is a Pydantic model
- `app/core/config.py` is the only place env vars are read
- Graph wiring lives in exactly one file; nodes never call each other
- Output validation is plain code, never a second LLM call grading the first
- Reasoning depth is set with `effort`, never a fixed thinking-token budget — current Claude
  models reject `budget_tokens` with a 400
- `config/` holds business-owned mappings only; provider and model settings live in `.env`

---

## Contributing to this template

Fix the template, not a generated project. A generated repo is a snapshot — editing its
structure and back-porting by hand is how the four projects this template came from ended up
with three different layer vocabularies.

```bash
git clone https://github.com/stella-international/stella-agent-template.git
cd stella-agent-template
pip install pytest pytest-cookies
pytest tests
```

`tests/test_bake.py` generates real projects and asserts on the result — a broken Jinja tag, a
hook that crashes, or a pruning rule that misses a directory fails here rather than in someone
else's new project. Add a case for whatever you change.

Iterate against your working copy before pushing:

```bash
cookiecutter . --no-input -f -o ../bake-output
```

When merging a change that alters the generated structure, tag it (`v1.1`) so in-flight projects
can pin the version they generated from.

### Layout of this repo

| Path | Purpose |
|---|---|
| `cookiecutter.json` | The prompts, their defaults, and the derived values |
| `hooks/pre_gen_project.py` | Answer validation — a non-zero exit aborts before any file is written |
| `hooks/post_gen_project.py` | Pruning, `.env` seeding, `git init` |
| `{{cookiecutter.repo_slug}}/` | Everything here is rendered through Jinja2, filenames included |
| `tests/test_bake.py` | Bake tests |

Inside `{{cookiecutter.repo_slug}}/`, `{{ ... }}` and `{% ... %}` are Jinja2 and are rendered at
generation time. A file that must keep literal braces goes in `_copy_without_render` in
`cookiecutter.json`.
