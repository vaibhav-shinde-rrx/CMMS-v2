"""Tenant routes: list, create, get, update, status. Permissions: TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, get_current_user, require_permission
from app.db.session import get_session
from app.schemas.pagination import PaginatedResponse
from app.schemas.tenant import TenantCreate, TenantDetail, TenantListItem, TenantStatusUpdate, TenantUpdate
from app.services.tenant_service import (
    create_tenant,
    get_tenant_by_id,
    list_tenants,
    set_tenant_status,
    update_tenant,
)

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("", response_model=PaginatedResponse[TenantListItem])
async def list_tenants_route(
    current_user: CurrentUser = require_permission("TENANT_VIEW"),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    search: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
) -> PaginatedResponse[TenantListItem]:
    """List tenants. Omit isActive = active only. Tenant Admin sees only JWT tenant."""
    return await list_tenants(session, current_user, pageNumber, pageSize, search=search, is_active=isActive)


@router.post("", response_model=TenantDetail, status_code=201)
async def create_tenant_route(
    body: TenantCreate,
    current_user: CurrentUser = require_permission("TENANT_CREATE"),
    session: AsyncSession = Depends(get_session),
) -> TenantDetail:
    """Create tenant. TenantCode system-generated; returned in response."""
    return await create_tenant(session, current_user, body)


@router.get("/{tenant_id}", response_model=TenantDetail)
async def get_tenant_route(
    tenant_id: str,
    current_user: CurrentUser = require_permission("TENANT_VIEW"),
    session: AsyncSession = Depends(get_session),
) -> TenantDetail:
    """Get tenant by id. 404 if not found or out-of-scope."""
    try:
        tid = uuid.UUID(tenant_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    return await get_tenant_by_id(session, current_user, tid)


@router.put("/{tenant_id}", response_model=TenantDetail)
async def update_tenant_route(
    tenant_id: str,
    body: TenantUpdate,
    current_user: CurrentUser = require_permission("TENANT_UPDATE"),
    session: AsyncSession = Depends(get_session),
) -> TenantDetail:
    """Update tenant. 409 on updatedAt mismatch or duplicate name."""
    try:
        tid = uuid.UUID(tenant_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    return await update_tenant(session, current_user, tid, body)


@router.patch("/{tenant_id}/status", response_model=TenantDetail)
async def set_tenant_status_route(
    tenant_id: str,
    body: TenantStatusUpdate,
    current_user: CurrentUser = require_permission("TENANT_STATUS"),
    session: AsyncSession = Depends(get_session),
) -> TenantDetail:
    """Activate or deactivate tenant. 400 with details if deactivation blocked by dependencies."""
    try:
        tid = uuid.UUID(tenant_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    return await set_tenant_status(session, current_user, tid, body)
