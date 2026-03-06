"""Health endpoints: liveness and readiness (no DB in Phase 1)."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_liveness() -> dict[str, str]:
    """Liveness: process is running. No dependency checks."""
    return {"status": "ok"}


@router.get("/ready")
async def health_ready() -> dict[str, str]:
    """Readiness: stub in Phase 1 (no DB check)."""
    return {"status": "ready"}
