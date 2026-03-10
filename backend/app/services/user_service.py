"""User management service: list, create, get, update, status. Scope and audit per FRD §5.2."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.core.security import hash_password
from app.db.repositories.tenant_user import TenantUserRepository
from app.db.repositories.user import UserRepository, get_user_groups_and_derived_roles
from app.db.repositories.user_group import UserGroupRepository
from app.db.repositories.user_group_user import UserGroupUserRepository
from app.models.enums import ActionType, EntityName
from app.models.tenant_user import TenantUser
from app.models.user import User
from app.models.user_group import UserGroup
from app.models.user_group_user import UserGroupUser
from app.schemas.pagination import PaginatedResponse
from app.schemas.user_mgmt import (
    GroupRef,
    DerivedRoleRef,
    UserCreate,
    UserDetail,
    UserListItem,
    UserStatusUpdate,
    UserUpdate,
)
from app.services.audit_service import log_domain_event
from app.utils.concurrency import updated_at_matches
from app.utils.scope import resolve_list_tenant_scope


def _user_snapshot(u: User) -> dict:
    """Audit snapshot; never include password_hash, password_salt, or password."""
    return {
        "user_id": str(u.user_id),
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_active": u.is_active,
    }


async def list_users(
    session: AsyncSession,
    current_user: CurrentUser,
    page_number: int,
    page_size: int,
    tenant_id_query: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    group_id: Optional[uuid.UUID] = None,
) -> PaginatedResponse[UserListItem]:
    """List users. Scope via resolve_list_tenant_scope (Tenant Admin = JWT tenant only)."""
    tenant_id = resolve_list_tenant_scope(current_user, tenant_id_query)
    repo = UserRepository(session)
    items, total_count = await repo.list_by_tenant(
        tenant_id,
        page_number=page_number,
        page_size=page_size,
        search=search,
        is_active=is_active,
        group_id=group_id,
    )
    total_pages = (total_count + page_size - 1) // page_size if page_size else 0
    list_items = [
        UserListItem(
            userId=u.user_id,
            firstName=u.first_name,
            lastName=u.last_name,
            email=u.email,
            isActive=u.is_active,
            tenantId=tenant_id,
            createdAt=u.created_at,
            updatedAt=u.updated_at,
        )
        for u in items
    ]
    return PaginatedResponse(
        items=list_items,
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )


async def create_user(
    session: AsyncSession,
    current_user: CurrentUser,
    body: UserCreate,
) -> UserDetail:
    """Create user: hash password, insert user + tenant_users + user_group_users. Email unique -> 409. groupIds must belong to tenantId."""
    user_repo = UserRepository(session)
    tenant_user_repo = TenantUserRepository(session)
    ug_repo = UserGroupRepository(session)
    ugu_repo = UserGroupUserRepository(session)

    if await user_repo.get_by_email_insensitive(body.email):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "USER_DUPLICATE_EMAIL", "message": "Email already registered."},
        )
    for gid in body.groupIds:
        gr = await ug_repo.get_by_id(gid)
        if gr is None or gr.tenant_id != body.tenantId:
            raise HTTPException(
                status_code=400,
                detail={"errorCode": "USER_GROUP_INVALID", "message": "All groupIds must belong to the given tenantId."},
            )
    hashed = hash_password(body.password)
    user = User(
        email=body.email,
        first_name=body.firstName.strip(),
        last_name=body.lastName.strip() if body.lastName else None,
        password_hash=hashed,
        auth_provider="LOCAL",
        is_active=True,
        created_by=current_user.user_id,
    )
    user = await user_repo.create(user)
    tu = TenantUser(
        tenant_id=body.tenantId,
        user_id=user.user_id,
        is_active=True,
        created_by=current_user.user_id,
    )
    await tenant_user_repo.create(tu)
    for gid in body.groupIds:
        ugu = UserGroupUser(
            user_group_id=gid,
            user_id=user.user_id,
            is_active=True,
            created_by=current_user.user_id,
        )
        await ugu_repo.create(ugu)
    await log_domain_event(
        session,
        EntityName.USER,
        ActionType.USER_CREATE,
        user.user_id,
        current_user.user_id,
        tenant_id=body.tenantId,
        new_value=_user_snapshot(user),
    )
    groups, roles = await get_user_groups_and_derived_roles(session, user.user_id, body.tenantId)
    return UserDetail(
        userId=user.user_id,
        firstName=user.first_name,
        lastName=user.last_name,
        email=user.email,
        isActive=user.is_active,
        tenantId=body.tenantId,
        createdAt=user.created_at,
        updatedAt=user.updated_at,
        groups=[GroupRef(userGroupId=g.user_group_id, groupName=g.group_name, tenantId=g.tenant_id) for g in groups],
        derivedRoles=[DerivedRoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
    )


async def get_user_by_id(
    session: AsyncSession,
    current_user: CurrentUser,
    user_id: uuid.UUID,
    tenant_id_scope: uuid.UUID,
) -> UserDetail:
    """Get user by id with groups and derived roles. 404 if not found or out-of-scope."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    from sqlalchemy import select
    from app.models.tenant_user import TenantUser
    tu_check = await session.execute(
        select(1).where(TenantUser.user_id == user_id, TenantUser.tenant_id == tenant_id_scope)
    )
    if tu_check.scalar_one() is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    groups, roles = await get_user_groups_and_derived_roles(session, user_id, tenant_id_scope)
    return UserDetail(
        userId=user.user_id,
        firstName=user.first_name,
        lastName=user.last_name,
        email=user.email,
        isActive=user.is_active,
        tenantId=tenant_id_scope,
        createdAt=user.created_at,
        updatedAt=user.updated_at,
        groups=[GroupRef(userGroupId=g.user_group_id, groupName=g.group_name, tenantId=g.tenant_id) for g in groups],
        derivedRoles=[DerivedRoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
    )


async def update_user(
    session: AsyncSession,
    current_user: CurrentUser,
    user_id: uuid.UUID,
    tenant_id_scope: uuid.UUID,
    body: UserUpdate,
) -> UserDetail:
    """Update user. Email immutable; replace groupIds; 409 on updatedAt mismatch. Audit USER_UPDATE and GROUP_MEMBER_*."""
    user_repo = UserRepository(session)
    ugu_repo = UserGroupUserRepository(session)
    ug_repo = UserGroupRepository(session)
    user = await user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    tu_check = await session.execute(
        select(1).where(TenantUser.user_id == user_id, TenantUser.tenant_id == tenant_id_scope)
    )
    if tu_check.scalar_one() is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    if not updated_at_matches(user.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "USER_CONCURRENCY", "message": "User was updated by another user."},
        )
    for gid in body.groupIds:
        gr = await ug_repo.get_by_id(gid)
        if gr is None or gr.tenant_id != tenant_id_scope:
            raise HTTPException(
                status_code=400,
                detail={"errorCode": "USER_GROUP_INVALID", "message": "All groupIds must belong to your tenant."},
            )
    existing_ugu = await ugu_repo.list_by_user(user_id)
    existing_in_tenant = []
    for e in existing_ugu:
        if await _group_belongs_to_tenant(session, e.user_group_id, tenant_id_scope):
            existing_in_tenant.append(e)
    existing_ids = {e.user_group_id for e in existing_in_tenant}
    new_ids = set(body.groupIds)
    added = new_ids - existing_ids
    removed = existing_ids - new_ids
    old_snapshot = _user_snapshot(user)
    if body.firstName is not None:
        user.first_name = body.firstName.strip()
    if body.lastName is not None:
        user.last_name = body.lastName.strip() if body.lastName else None
    now = datetime.utcnow()
    user.updated_at = now
    user.updated_by = current_user.user_id
    await user_repo.update(user)
    for e in existing_in_tenant:
        if e.user_group_id in removed:
            e.is_active = False
            e.updated_at = now
            e.updated_by = current_user.user_id
            await ugu_repo.update(e)
            await log_domain_event(
                session,
                EntityName.USER_GROUP,
                ActionType.GROUP_MEMBER_REMOVED,
                user_id,
                current_user.user_id,
                tenant_id=tenant_id_scope,
                new_value={"user_id": str(user_id), "user_group_id": str(e.user_group_id)},
            )
    for gid in added:
        ugu = UserGroupUser(
            user_group_id=gid,
            user_id=user_id,
            is_active=True,
            created_by=current_user.user_id,
        )
        await ugu_repo.create(ugu)
        await log_domain_event(
            session,
            EntityName.USER_GROUP,
            ActionType.GROUP_MEMBER_ADDED,
            user_id,
            current_user.user_id,
            tenant_id=tenant_id_scope,
            new_value={"user_id": str(user_id), "user_group_id": str(gid)},
        )
    await log_domain_event(
        session,
        EntityName.USER,
        ActionType.USER_UPDATE,
        user_id,
        current_user.user_id,
        tenant_id=tenant_id_scope,
        old_value=old_snapshot,
        new_value=_user_snapshot(user),
    )
    groups, roles = await get_user_groups_and_derived_roles(session, user_id, tenant_id_scope)
    return UserDetail(
        userId=user.user_id,
        firstName=user.first_name,
        lastName=user.last_name,
        email=user.email,
        isActive=user.is_active,
        tenantId=tenant_id_scope,
        createdAt=user.created_at,
        updatedAt=user.updated_at,
        groups=[GroupRef(userGroupId=g.user_group_id, groupName=g.group_name, tenantId=g.tenant_id) for g in groups],
        derivedRoles=[DerivedRoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
    )


async def _group_belongs_to_tenant(session: AsyncSession, user_group_id: uuid.UUID, tenant_id: uuid.UUID) -> bool:
    r = await session.execute(
        select(1).where(UserGroup.user_group_id == user_group_id, UserGroup.tenant_id == tenant_id)
    )
    return r.scalar_one() is not None


async def set_user_status(
    session: AsyncSession,
    current_user: CurrentUser,
    user_id: uuid.UUID,
    tenant_id_scope: uuid.UUID,
    body: UserStatusUpdate,
) -> UserDetail:
    """Set user is_active. Audit USER_ACTIVATE or USER_DEACTIVATE."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    tu_check = await session.execute(
        select(1).where(TenantUser.user_id == user_id, TenantUser.tenant_id == tenant_id_scope)
    )
    if tu_check.scalar_one() is None:
        raise HTTPException(status_code=404, detail={"errorCode": "USER_NOT_FOUND", "message": "User not found."})
    if not updated_at_matches(user.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "USER_CONCURRENCY", "message": "User was updated by another user."},
        )
    old_snapshot = _user_snapshot(user)
    user.is_active = body.isActive
    now = datetime.utcnow()
    user.updated_at = now
    user.updated_by = current_user.user_id
    await user_repo.update(user)
    action = ActionType.USER_ACTIVATE if body.isActive else ActionType.USER_DEACTIVATE
    await log_domain_event(
        session,
        EntityName.USER,
        action,
        user_id,
        current_user.user_id,
        tenant_id=tenant_id_scope,
        old_value=old_snapshot,
        new_value=_user_snapshot(user),
    )
    groups, roles = await get_user_groups_and_derived_roles(session, user_id, tenant_id_scope)
    return UserDetail(
        userId=user.user_id,
        firstName=user.first_name,
        lastName=user.last_name,
        email=user.email,
        isActive=user.is_active,
        tenantId=tenant_id_scope,
        createdAt=user.created_at,
        updatedAt=user.updated_at,
        groups=[GroupRef(userGroupId=g.user_group_id, groupName=g.group_name, tenantId=g.tenant_id) for g in groups],
        derivedRoles=[DerivedRoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
    )
