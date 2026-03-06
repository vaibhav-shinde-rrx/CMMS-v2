"""API v1 router (versioned prefix)."""

from fastapi import APIRouter

# Placeholder v1 router; health is at root for orchestrator compatibility
api_v1_router = APIRouter(prefix="/api/v1", tags=["v1"])
