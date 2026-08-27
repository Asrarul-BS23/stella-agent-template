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
| `repo_slug` | derived kebab-case | The **product folder** — not a repo itself |
| `api_slug` | `<repo_slug>-api` | Must end in `-api`. The API repo. The UI repo sits beside it as `<repo_slug>-ui`. |
| `description` | one line | Goes into `pyproject.toml` and the service README |
| `author_name` | Asrarul Hoque | **Change this to your own name** — it becomes the `# Modified by:` header on every generated file |
| `python_version` | 3.11 | Drives `requires-python`, the ruff target, and the Docker base image |
| `pipeline_name` | `triage` | snake_case. Becomes `app/workers/<name>/`, `app/schemas/<name>.py`, the route prefix, and the state class name (`triage` → `TriageState`) |
| `llm_provider` | anthropic / openai / ollama | Only the selected adapter is generated |
| `llm_model` | `claude-opus-5` | Validated — a dotted or date-suffixed Claude ID is rejected |
| `include_domain_layer` | no | `app/domain/` for deterministic, LLM-free business rules |
| `include_business_config` | no | `config/` + its YAML loader. Only when a non-engineer genuinely owns some values — otherwise everything is `.env`. |
| `include_services_layer` | yes | `app/services/` clients for other systems |
| `include_sqs` | yes | Publisher, consumer, DLQ watcher, queue bootstrap |
| `include_db` | yes | `app/infra/db/` for the engine and idempotency dedup |
| `include_eval_harness` | yes | `tests/eval/` labelled-sample scoring |
| `include_docker` | yes | Dockerfile + the service compose stack |
| `include_bmad_docs` | yes | `bmad-docs/architecture/` pre-filled for this product |

Answering `no` to an `include_*` prompt drops that directory and every reference to it from the
generated architecture docs.

---

## What you get

**This is scaffolding, not a starter app.** No project module is written for you and no stub is
left to delete. Each layer directory arrives as an empty Python package; what belongs in it and
which boundaries it must hold are stated in the generated `project-structure.md`.

The generated tree is a **product folder holding two repos**. The product folder is not itself a
repository — only the services are. `git init` runs in the API directory.

```
trade-break-triage/                     product folder — not a repo
│
├── bmad-docs/
│   └── architecture/
│       ├── project-structure.md        ## API / ## UI / ## Boundary
│       ├── tech-stack.md               ## Shared / ## API / ## UI
│       ├── coding-standards-api.md     Python
│       └── coding-standards-ui.md      TypeScript
│
├── trade-break-triage-api/             ← the repo
│   ├── .gitignore, README.md
│   ├── docker-compose.yml              this service's stack
│   ├── Dockerfile, .dockerignore, .env.example
│   ├── pyproject.toml                  ruff, mypy, pytest config only
│   ├── requirements.in → .txt, requirements-dev.in → .txt
│   ├── run.py
│   ├── app/
│   │   ├── main.py, api/health.py
│   │   ├── core/                       config.py (+ yaml_config.py, optional)
│   │   ├── domain/                     (optional layer)
│   │   ├── workers/<pipeline>/nodes/   empty packages
│   │   ├── services/
│   │   ├── infra/                      llm/ prompts/ sqs/ db/
│   │   ├── schemas/                    response.py
│   │   └── utils/                      logging.py, exceptions.py
│   ├── config/                         (optional) routing_map.yaml, validated at startup
│   ├── logs/
│   └── tests/                          conftest.py, unit/, integration/, eval/
│
└── trade-break-triage-ui/              ← a separate repo, with its own compose
```

The UI is not generated — it is its own repo, created separately. What the template does provide
is its architecture: the expected `src/` structure, the TypeScript standards, and the contract
between the two, all in `bmad-docs/`. That is why `bmad-docs/` sits at the product level rather
than inside the API repo — bury it in the API and the UI work has no document set to plan against.

Seven or eight Python files ship — the cross-project plumbing that would otherwise be retyped
identically in every repo:

| File | Why it ships |
|---|---|
| `app/core/config.py` | The `Settings` object — the only reader of env vars |
| `app/core/yaml_config.py` | Only with `include_business_config` — loads `config/*.yaml` and `require_keys()` |
| `app/utils/logging.py` | `get_logger()` with the `extra={...}` context formatter |
| `app/utils/exceptions.py` | The exception hierarchy, one module |
| `app/schemas/response.py` | `APIResponse[T]`, the envelope every endpoint returns |
| `app/api/health.py` | The health route, and the reference for the response shape |
| `app/main.py` | App factory, startup config validation, error handlers |
| `run.py` | Dev entrypoint |

So `app/infra/sqs/` arrives as an empty package. The five modules to write and the
delete-after-commit invariant they must preserve are stated in `project-structure.md` — not in a
`publisher.py` with `raise NotImplementedError` in it. The rules survive; the files are yours.

There are no per-directory READMEs. One authoritative structure document beats twelve satellite
files that drift out of sync with it.

What runs immediately on a fresh generation: `pytest` (2 smoke tests — settings load, startup
validation passes and `/health` answers), `ruff check .`, and `mypy app` under `--strict`. All
three are clean, so the first thing you add is measured against a green baseline.

The target structure — every module you are expected to create, and the boundaries between them —
is written out in the generated `bmad-docs/architecture/project-structure.md`.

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
| `hooks/post_gen_project.py` | Pruning, `.env` seeding, `git init` inside the API directory |
| `{{cookiecutter.repo_slug}}/` | Everything here is rendered through Jinja2, filenames included |
| `tests/test_bake.py` | Bake tests |

Inside `{{cookiecutter.repo_slug}}/`, `{{ ... }}` and `{% ... %}` are Jinja2 and are rendered at
generation time. A file that must keep literal braces goes in `_copy_without_render` in
`cookiecutter.json`.
