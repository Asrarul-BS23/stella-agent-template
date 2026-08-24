# Modified by: {{ cookiecutter.author_name }}
"""The single database engine for the app — every repository borrows its connection from here."""

from sqlalchemy.ext.asyncio import AsyncEngine


def get_engine() -> AsyncEngine:
    """Return the process-wide async engine, created once on first use.

    Build the connection URL from Settings. Use a SQL login when MSSQL_USER is set; fall back to
    trusted_connection otherwise — a Linux container has no Windows identity to present.
    """
    raise NotImplementedError
