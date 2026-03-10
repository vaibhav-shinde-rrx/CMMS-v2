"""User group service: list, create, get, update, status. Scope and audit per FRD §5.3."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.repositories.group_role import GroupRoleRepository
from app.db.repositories.role import RoleRepository
from app.db.repositories.user_group import (
    UserGroupRepository,
    get_group_roles_and_user_count,
)
from app.models.enums import ActionType, EntityName
from app.models.group_role import GroupRole
from app.models.user_group import UserGroup
from app.schemas.pagination import PaginatedResponse
from app.schemas.user_group import (
    RoleRef,
    UserGroupCreate,
    UserGroupDetail,
    UserGroupListItem,
    UserGroupStatusUpdate,
    UserGroupUpdate,
)
from app.services.audit_service import log_domain_event
from app.utils.concurrency import updated_at_matches
from app.utils.scope import resolve_list_tenant_scope


def _group_snapshot(g: UserGroup) -> dict:
    return {
        "user_group_id": str(g.user_group_id),
        "group_name": g.group_name,
        "tenant_id": str(g.tenant_id),
        "is_active": g.is_active,
    }


async def list_user_groups(
    session: AsyncSession,
    current_user: CurrentUser,
    page_number: int,
    page_size: int,
    tenant_id_query: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> PaginatedResponse[UserGroupListItem]:
    """List user groups. Scope via resolve_list_tenant_scope."""
    tenant_id = resolve_list_tenant_scope(current_user, tenant_id_query)
    repo = UserGroupRepository(session)
    items, total_count = await repo.list_(
        tenant_id_scope=tenant_id,
        is_active=is_active,
        search=search,
        page_number=page_number,
        page_size=page_size,
    )
    total_pages = (total_count + page_size - 1) // page_size if page_size else 0
    return PaginatedResponse(
        items=[
            UserGroupListItem(
                userGroupId=g.user_group_id,
                groupName=g.group_name,
                description=g.description,
                tenantId=g.tenant_id,
                isActive=g.is_active,
                createdAt=g.created_at,
                updatedAt=g.updated_at,
                createdBy=g.created_by,
                updatedBy=g.updated_by,
            )
            for g in items
        ],
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )


async def create_user_group(
    session: AsyncSession,
    current_user: CurrentUser,
    body: UserGroupCreate,
) -> UserGroupDetail:
    """Create user group. groupName unique per tenant (case-insensitive) -> 409. Optional roleIds (same tenant)."""
    repo = UserGroupRepository(session)
    role_repo = RoleRepository(session)
    gr_repo = GroupRoleRepository(session)
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if await repo.get_by_name_insensitive(tenant_id, body.groupName):
        raise HTTPException(
            status_code=409,
            detail={
                "errorCode": "GROUP_DUPLICATE_NAME",
                "message": "Group name already exists in this tenant.",
            },
        )
    role_ids = body.roleIds or []
    for rid in role_ids:
        role = await role_repo.get_by_id(rid)
        if role is None or role.tenant_id != tenant_id:
            raise HTTPException(
                status_code=400,
                detail={"errorCode": "GROUP_INVALID_ROLE", "message": "All roleIds must belong to your tenant."},
            )
    group = UserGroup(
        tenant_id=tenant_id,
        group_name=body.groupName.strip(),
        description=body.description,
        is_active=True,
        created_by=current_user.user_id,
    )
    group = await repo.create(group)
    for rid in role_ids:
        gr = GroupRole(
            user_group_id=group.user_group_id,
            role_id=rid,
            is_active=True,
            created_by=current_user.user_id,
        )
        await gr_repo.create(gr)
    await log_domain_event(
        session,
        EntityName.USER_GROUP,
        ActionType.GROUP_CREATE,
        group.user_group_id,
        current_user.user_id,
        tenant_id=tenant_id,
        new_value=_group_snapshot(group),
    )
    roles, user_count = await get_group_roles_and_user_count(session, group.user_group_id)
    return UserGroupDetail(
        userGroupId=group.user_group_id,
        groupName=group.group_name,
        description=group.description,
        tenantId=group.tenant_id,
        isActive=group.is_active,
        createdAt=group.created_at,
        updatedAt=group.updated_at,
        createdBy=group.created_by,
        updatedBy=group.updated_by,
        roles=[RoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
        userCount=user_count,
    )


async def get_user_group_by_id(
    session: AsyncSession,
    current_user: CurrentUser,
    group_id: uuid.UUID,
) -> UserGroupDetail:
    """Get user group by id with roles and userCount. 404 if not found or out-of-scope."""
    repo = UserGroupRepository(session)
    group = await repo.get_by_id(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if group.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    roles, user_count = await get_group_roles_and_user_count(session, group_id)
    return UserGroupDetail(
        userGroupId=group.user_group_id,
        groupName=group.group_name,
        description=group.description,
        tenantId=group.tenant_id,
        isActive=group.is_active,
        createdAt=group.created_at,
        updatedAt=group.updated_at,
        createdBy=group.created_by,
        updatedBy=group.updated_by,
        roles=[RoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
        userCount=user_count,
    )


async def update_user_group(
    session: AsyncSession,
    current_user: CurrentUser,
    group_id: uuid.UUID,
    body: UserGroupUpdate,
) -> UserGroupDetail:
    """Update user group. 409 on updatedAt mismatch or duplicate name. Replace group_roles."""
    repo = UserGroupRepository(session)
    role_repo = RoleRepository(session)
    gr_repo = GroupRoleRepository(session)
    group = await repo.get_by_id(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if group.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    if not updated_at_matches(group.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "GROUP_CONCURRENCY", "message": "User group was updated by another user."},
        )
    old_snapshot = _group_snapshot(group)
    if body.groupName is not None:
        if await repo.get_by_name_insensitive(tenant_id, body.groupName, exclude_group_id=group_id):
            raise HTTPException(
                status_code=409,
                detail={
                    "errorCode": "GROUP_DUPLICATE_NAME",
                    "message": "Group name already exists in this tenant.",
                },
            )
        group.group_name = body.groupName.strip()
    if body.description is not None:
        group.description = body.description
    role_ids = body.roleIds if body.roleIds is not None else []
    for rid in role_ids:
        role = await role_repo.get_by_id(rid)
        if role is None or role.tenant_id != tenant_id:
            raise HTTPException(
                status_code=400,
                detail={"errorCode": "GROUP_INVALID_ROLE", "message": "All roleIds must belong to your tenant."},
            )
    now = datetime.utcnow()
    group.updated_at = now
    group.updated_by = current_user.user_id
    await repo.update(group)
    existing_gr = await gr_repo.list_by_user_group(group_id)
    existing_ids = {g.role_id for g in existing_gr if g.is_active}
    new_ids = set(role_ids)
    to_add = new_ids - existing_ids
    to_remove = existing_ids - new_ids
    for g in existing_gr:
        if g.role_id in to_remove:
            g.is_active = False
            g.updated_at = now
            g.updated_by = current_user.user_id
            await gr_repo.update(g)
    for rid in to_add:
        gr = GroupRole(
            user_group_id=group_id,
            role_id=rid,
            is_active=True,
            created_by=current_user.user_id,
        )
        await gr_repo.create(gr)
    await log_domain_event(
        session,
        EntityName.USER_GROUP,
        ActionType.GROUP_UPDATE,
        group_id,
        current_user.user_id,
        tenant_id=tenant_id,
        old_value=old_snapshot,
        new_value=_group_snapshot(group),
    )
    roles, user_count = await get_group_roles_and_user_count(session, group_id)
    return UserGroupDetail(
        userGroupId=group.user_group_id,
        groupName=group.group_name,
        description=group.description,
        tenantId=group.tenant_id,
        isActive=group.is_active,
        createdAt=group.created_at,
        updatedAt=group.updated_at,
        createdBy=group.created_by,
        updatedBy=group.updated_by,
        roles=[RoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
        userCount=user_count,
    )


async def set_user_group_status(
    session: AsyncSession,
    current_user: CurrentUser,
    group_id: uuid.UUID,
    body: UserGroupStatusUpdate,
) -> UserGroupDetail:
    """Activate or deactivate user group. 400 with activeUserCount if deactivation blocked by active members."""
    repo = UserGroupRepository(session)
    group = await repo.get_by_id(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if group.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "GROUP_NOT_FOUND", "message": "User group not found."})
    if not updated_at_matches(group.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "GROUP_CONCURRENCY", "message": "User group was updated by another user."},
        )
    if not body.isActive:
        active_count = await repo.count_active_user_group_users(group_id)
        if active_count > 0:
            raise HTTPException(
                status_code=400,
                detail={
                    "errorCode": "GROUP_DEACTIVATE_DEPENDENCIES",
                    "message": "Cannot deactivate group while it has active members.",
                    "details": {"activeUserCount": active_count},
                },
            )
    old_snapshot = _group_snapshot(group)
    group.is_active = body.isActive
    now = datetime.utcnow()
    group.updated_at = now
    group.updated_by = current_user.user_id
    await repo.update(group)
    action = ActionType.GROUP_ACTIVATE if body.isActive else ActionType.GROUP_DEACTIVATE
    await log_domain_event(
        session,
        EntityName.USER_GROUP,
        action,
        group_id,
        current_user.user_id,
        tenant_id=tenant_id,
        old_value=old_snapshot,
        new_value=_group_snapshot(group),
    )
    roles, user_count = await get_group_roles_and_user_count(session, group_id)
    return UserGroupDetail(
        userGroupId=group.user_group_id,
        groupName=group.group_name,
        description=group.description,
        tenantId=group.tenant_id,
        isActive=group.is_active,
        createdAt=group.created_at,
        updatedAt=group.updated_at,
        createdBy=group.created_by,
        updatedBy=group.updated_by,
        roles=[RoleRef(roleId=r.role_id, roleName=r.role_name, tenantId=r.tenant_id) for r in roles],
        userCount=user_count,
    )
