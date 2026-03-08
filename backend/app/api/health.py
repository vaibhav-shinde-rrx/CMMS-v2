"""Health endpoints: liveness and readiness."""

from fastapi import APIRouter, Response
from sqlalchemy import text

from app.db.session import engine

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_liveness() -> dict[str, str]:
    """Liveness: process is running. No dependency checks."""
    return {"status": "ok"}


@router.get("/ready", response_model=None)
async def health_ready():
    """Readiness: 200 when DB is reachable, 503 when not."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        return Response(
            content='{"status":"unavailable","detail":"database unreachable"}',
            media_type="application/json",
            status_code=503,
        )
