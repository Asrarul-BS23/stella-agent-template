# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Repository layout

| Path | Contents |
|---|---|
| `{{ cookiecutter.api_slug }}/` | The service — FastAPI app, pipeline workers, infrastructure adapters |
{%- if cookiecutter.include_bmad_docs == "yes" %}
| `bmad-docs/` | Architecture, implementation plans, QA notes — the BMAD document set |
{%- endif %}

A UI, if one is added later, lands beside the API as `{{ cookiecutter.repo_slug }}-ui/`.

## Getting started

```bash
cd {{ cookiecutter.api_slug }}
{% if cookiecutter.dep_manager == "uv" -%}
uv sync
{% else -%}
python -m venv .venv && .venv/Scripts/activate
pip install pip-tools
pip-compile requirements.in && pip-compile requirements-dev.in
pip install -r requirements.txt -r requirements-dev.txt
{% endif -%}
# set {{ cookiecutter.llm_provider|upper }}_API_KEY in .env
python run.py
```
