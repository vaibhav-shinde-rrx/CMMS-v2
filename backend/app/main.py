"""FastAPI application entrypoint."""

import subprocess
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.api import health
from app.api.v1 import api_v1_router
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.db.init_db import seed
from app.db.session import async_session_factory

# Retry config for migrations when Postgres is not yet ready (e.g. compose depends_on: service_started).
_MIGRATION_RETRY_SECONDS = 60
_MIGRATION_RETRY_INTERVALS = (2, 4, 8, 10, 12, 12, 12)  # sum <= _MIGRATION_RETRY_SECONDS


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: run migrations with retry (Postgres may not be ready), then seed; exit on failure after retries."""
    setup_logging()
    backend_dir = Path(__file__).resolve().parent.parent
    elapsed = 0
    for i, wait_sec in enumerate(_MIGRATION_RETRY_INTERVALS):
        if elapsed >= _MIGRATION_RETRY_SECONDS:
            sys.stderr.write("alembic upgrade failed: Postgres not ready within retry window\n")
            sys.exit(1)
        result = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=backend_dir,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            break
        sys.stderr.write(result.stderr or result.stdout or "alembic upgrade failed\n")
        if elapsed + wait_sec >= _MIGRATION_RETRY_SECONDS:
            sys.exit(1)
        time.sleep(wait_sec)
        elapsed += wait_sec
    else:
        sys.stderr.write("alembic upgrade failed after retries\n")
        sys.exit(1)
    async with async_session_factory() as session:
        await seed(session)
        await session.commit()
    yield
    # Shutdown: nothing to close


def create_app() -> FastAPI:
    """Create and configure the FastAPI app."""
    settings = get_settings()
    app = FastAPI(
        title="CMMS Backend",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(health.router)
    app.include_router(api_v1_router)
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True,
    )
