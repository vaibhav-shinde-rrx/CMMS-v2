"""User routes: GET /users/me (current user), GET/POST /users, GET/PUT/PATCH /users/{userId}."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, get_current_user, require_permission
from app.db.repositories.user import UserRepository
from app.db.session import get_session
from app.schemas.auth import CurrentUserResponse
from app.schemas.pagination import PaginatedResponse
from app.schemas.user_mgmt import (
    UserCreate,
    UserDetail,
    UserListItem,
    UserStatusUpdate,
    UserUpdate,
)
from app.services.user_service import (
    create_user,
    get_user_by_id,
    list_users,
    set_user_status,
    update_user,
)
from app.utils.scope import resolve_list_tenant_scope

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=CurrentUserResponse)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> CurrentUserResponse:
    """Return current authenticated user profile and permission keys."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(current_user.user_id)
    if user is None:
        return CurrentUserResponse(
            user_id=current_user.user_id,
            email=current_user.email,
            first_name="",
            last_name=None,
            tenant_id=current_user.tenant_id,
            is_system_user=current_user.is_system_user,
            permissions=current_user.permissions,
        )
    return CurrentUserResponse(
        user_id=user.user_id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        tenant_id=current_user.tenant_id,
        is_system_user=user.is_system_user,
        permissions=current_user.permissions,
    )


@router.get("", response_model=PaginatedResponse[UserListItem])
async def list_users_route(
    current_user: CurrentUser = require_permission("USER_VIEW"),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    tenantId: Optional[uuid.UUID] = Query(None),
    search: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
    groupId: Optional[uuid.UUID] = Query(None),
) -> PaginatedResponse[UserListItem]:
    """List users. Optional tenantId for System Admin; Tenant Admin ignores tenantId."""
    return await list_users(
        session,
        current_user,
        pageNumber,
        pageSize,
        tenant_id_query=tenantId,
        search=search,
        is_active=isActive,
        group_id=groupId,
    )


@router.post("", response_model=UserDetail, status_code=201)
async def create_user_route(
    body: UserCreate,
    current_user: CurrentUser = require_permission("USER_CREATE"),
    session: AsyncSession = Depends(get_session),
) -> UserDetail:
    """Create user. Password hashed; tenant_users and user_group_users created. Email unique -> 409."""
    return await create_user(session, current_user, body)


@router.get("/{user_id}", response_model=UserDetail)
async def get_user_route(
    user_id: str,
    current_user: CurrentUser = require_permission("USER_VIEW"),
    session: AsyncSession = Depends(get_session),
) -> UserDetail:
    """Get user by id with groups and derived roles. 404 if not found or out-of-scope."""
    try:
        uid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    tenant_id_scope = resolve_list_tenant_scope(current_user, None)
    return await get_user_by_id(session, current_user, uid, tenant_id_scope)


@router.put("/{user_id}", response_model=UserDetail)
async def update_user_route(
    user_id: str,
    body: UserUpdate,
    current_user: CurrentUser = require_permission("USER_UPDATE"),
    session: AsyncSession = Depends(get_session),
) -> UserDetail:
    """Update user. Email immutable; groupIds replace. 409 on updatedAt mismatch."""
    try:
        uid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    tenant_id_scope = resolve_list_tenant_scope(current_user, None)
    return await update_user(session, current_user, uid, tenant_id_scope, body)


@router.patch("/{user_id}/status", response_model=UserDetail)
async def set_user_status_route(
    user_id: str,
    body: UserStatusUpdate,
    current_user: CurrentUser = require_permission("USER_STATUS"),
    session: AsyncSession = Depends(get_session),
) -> UserDetail:
    """Activate or deactivate user. 409 on updatedAt mismatch."""
    try:
        uid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    tenant_id_scope = resolve_list_tenant_scope(current_user, None)
    return await set_user_status(session, current_user, uid, tenant_id_scope, body)
