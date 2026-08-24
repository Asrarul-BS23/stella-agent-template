# Modified by: {{ cookiecutter.author_name }}
"""The single database engine for the app — every repository borrows its connection from here."""

from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.config import get_settings


def _connection_url() -> str:
    """Build the async ODBC connection URL, choosing SQL login or integrated auth."""
    settings = get_settings()
    driver = settings.mssql_driver.replace(" ", "+")
    base = f"{settings.mssql_server}/{settings.mssql_database}"
    if settings.mssql_user:
        credentials = f"{settings.mssql_user}:{settings.mssql_password}@"
        auth = ""
    else:
        # No Windows identity to present (e.g. a Linux container) means no integrated auth.
        credentials = ""
        auth = "&trusted_connection=yes"
    return (
        f"mssql+aioodbc://{credentials}{base}"
        f"?driver={driver}&TrustServerCertificate=yes{auth}"
    )


@lru_cache
def get_engine() -> AsyncEngine:
    """Return the process-wide async engine, created once on first use."""
    return create_async_engine(_connection_url(), pool_pre_ping=True)
