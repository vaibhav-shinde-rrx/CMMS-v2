"""Role routes: list, create, get, update, status. Permissions: ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, require_permission
from app.db.session import get_session
from app.schemas.pagination import PaginatedResponse
from app.schemas.role import (
    RoleCreate,
    RoleDetail,
    RoleListItem,
    RoleStatusUpdate,
    RoleUpdate,
)
from app.services.role_service import (
    create_role,
    get_role_by_id,
    list_roles,
    set_role_status,
    update_role,
)

router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("", response_model=PaginatedResponse[RoleListItem])
async def list_roles_route(
    current_user: CurrentUser = require_permission("ROLE_VIEW"),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    tenantId: Optional[uuid.UUID] = Query(None),
    search: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
) -> PaginatedResponse[RoleListItem]:
    """List roles. Optional tenantId for System Admin."""
    return await list_roles(
        session,
        current_user,
        pageNumber,
        pageSize,
        tenant_id_query=tenantId,
        search=search,
        is_active=isActive,
    )


@router.post("", response_model=RoleDetail, status_code=201)
async def create_role_route(
    body: RoleCreate,
    current_user: CurrentUser = require_permission("ROLE_CREATE"),
    session: AsyncSession = Depends(get_session),
) -> RoleDetail:
    """Create role. roleName unique per tenant; permissionIds must exist and be active. 409 duplicate name; 400 invalid permission."""
    return await create_role(session, current_user, body)


@router.get("/{role_id}", response_model=RoleDetail)
async def get_role_route(
    role_id: str,
    current_user: CurrentUser = require_permission("ROLE_VIEW"),
    session: AsyncSession = Depends(get_session),
) -> RoleDetail:
    """Get role by id with permissions and groupCount. 404 if not found or out-of-scope."""
    try:
        rid = uuid.UUID(role_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    return await get_role_by_id(session, current_user, rid)


@router.put("/{role_id}", response_model=RoleDetail)
async def update_role_route(
    role_id: str,
    body: RoleUpdate,
    current_user: CurrentUser = require_permission("ROLE_UPDATE"),
    session: AsyncSession = Depends(get_session),
) -> RoleDetail:
    """Update role. 409 on updatedAt mismatch or duplicate name. At least one permission; invalid/inactive -> 400."""
    try:
        rid = uuid.UUID(role_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    return await update_role(session, current_user, rid, body)


@router.patch("/{role_id}/status", response_model=RoleDetail)
async def set_role_status_route(
    role_id: str,
    body: RoleStatusUpdate,
    current_user: CurrentUser = require_permission("ROLE_STATUS"),
    session: AsyncSession = Depends(get_session),
) -> RoleDetail:
    """Activate or deactivate role. 400 with activeGroupCount if role has active group assignments."""
    try:
        rid = uuid.UUID(role_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    return await set_role_status(session, current_user, rid, body)
