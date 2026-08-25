# app/core/

The configuration layer. The only place environment variables and config files are read.

## What ships here

- `config.py` — the `Settings` object and `get_settings()`. Add a field per env var this project
  needs. Nothing anywhere else in the app calls `os.getenv()`.
- `yaml_config.py` — loads and caches a file from `config/`, and `require_keys()` for startup
  validation

## Rules

- Config required for correct operation fails startup loudly if missing or malformed — never a
  silent default that masks a real gap
- Secrets and connection targets live in `.env`; business-owned mappings live in `config/`
