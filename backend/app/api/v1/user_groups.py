"""User group routes: list, create, get, update, status. Permissions: GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, require_permission
from app.db.session import get_session
from app.schemas.pagination import PaginatedResponse
from app.schemas.user_group import (
    UserGroupCreate,
    UserGroupDetail,
    UserGroupListItem,
    UserGroupStatusUpdate,
    UserGroupUpdate,
)
from app.services.user_group_service import (
    create_user_group,
    get_user_group_by_id,
    list_user_groups,
    set_user_group_status,
    update_user_group,
)

router = APIRouter(prefix="/user-groups", tags=["user-groups"])


@router.get("", response_model=PaginatedResponse[UserGroupListItem])
async def list_user_groups_route(
    current_user: CurrentUser = require_permission("GROUP_VIEW"),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    tenantId: Optional[uuid.UUID] = Query(None),
    search: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
) -> PaginatedResponse[UserGroupListItem]:
    """List user groups. Optional tenantId for System Admin."""
    return await list_user_groups(
        session,
        current_user,
        pageNumber,
        pageSize,
        tenant_id_query=tenantId,
        search=search,
        is_active=isActive,
    )


@router.post("", response_model=UserGroupDetail, status_code=201)
async def create_user_group_route(
    body: UserGroupCreate,
    current_user: CurrentUser = require_permission("GROUP_CREATE"),
    session: AsyncSession = Depends(get_session),
) -> UserGroupDetail:
    """Create user group. groupName unique per tenant -> 409."""
    return await create_user_group(session, current_user, body)


@router.get("/{group_id}", response_model=UserGroupDetail)
async def get_user_group_route(
    group_id: str,
    current_user: CurrentUser = require_permission("GROUP_VIEW"),
    session: AsyncSession = Depends(get_session),
) -> UserGroupDetail:
    """Get user group by id with roles and userCount. 404 if not found or out-of-scope."""
    try:
        gid = uuid.UUID(group_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    return await get_user_group_by_id(session, current_user, gid)


@router.put("/{group_id}", response_model=UserGroupDetail)
async def update_user_group_route(
    group_id: str,
    body: UserGroupUpdate,
    current_user: CurrentUser = require_permission("GROUP_UPDATE"),
    session: AsyncSession = Depends(get_session),
) -> UserGroupDetail:
    """Update user group. 409 on updatedAt mismatch or duplicate name. Replace group_roles."""
    try:
        gid = uuid.UUID(group_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    return await update_user_group(session, current_user, gid, body)


@router.patch("/{group_id}/status", response_model=UserGroupDetail)
async def set_user_group_status_route(
    group_id: str,
    body: UserGroupStatusUpdate,
    current_user: CurrentUser = require_permission("GROUP_STATUS"),
    session: AsyncSession = Depends(get_session),
) -> UserGroupDetail:
    """Activate or deactivate user group. 400 with activeUserCount if group has active members."""
    try:
        gid = uuid.UUID(group_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    return await set_user_group_status(session, current_user, gid, body)
