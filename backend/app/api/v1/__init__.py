"""API v1 router (versioned prefix)."""

from fastapi import APIRouter

from app.api.v1 import audit_logs, auth, permissions, roles, tenants, user_groups, users

# Placeholder v1 router; health is at root for orchestrator compatibility
api_v1_router = APIRouter(prefix="/api/v1", tags=["v1"])
api_v1_router.include_router(audit_logs.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(permissions.router)
api_v1_router.include_router(roles.router)
api_v1_router.include_router(tenants.router)
api_v1_router.include_router(user_groups.router)
api_v1_router.include_router(users.router)
