"""Role service: list, create, get, update, status. Scope and audit per FRD §5.4."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.repositories.module_permission import ModulePermissionRepository
from app.db.repositories.role import RoleRepository, get_role_permissions_and_group_count
from app.db.repositories.role_module_permission import RoleModulePermissionRepository
from app.models.enums import ActionType, EntityName
from app.models.role import Role
from app.models.role_module_permission import RoleModulePermission
from app.schemas.pagination import PaginatedResponse
from app.schemas.role import (
    PermissionRef,
    RoleCreate,
    RoleDetail,
    RoleListItem,
    RoleStatusUpdate,
    RoleUpdate,
)
from app.services.audit_service import log_domain_event
from app.utils.concurrency import updated_at_matches
from app.utils.scope import resolve_list_tenant_scope


def _role_snapshot(r: Role) -> dict:
    return {
        "role_id": str(r.role_id),
        "role_name": r.role_name,
        "tenant_id": str(r.tenant_id),
        "is_active": r.is_active,
    }


async def list_roles(
    session: AsyncSession,
    current_user: CurrentUser,
    page_number: int,
    page_size: int,
    tenant_id_query: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> PaginatedResponse[RoleListItem]:
    """List roles. Scope via resolve_list_tenant_scope."""
    tenant_id = resolve_list_tenant_scope(current_user, tenant_id_query)
    repo = RoleRepository(session)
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
            RoleListItem(
                roleId=r.role_id,
                roleName=r.role_name,
                description=r.description,
                tenantId=r.tenant_id,
                isActive=r.is_active,
                createdAt=r.created_at,
                updatedAt=r.updated_at,
                createdBy=r.created_by,
                updatedBy=r.updated_by,
            )
            for r in items
        ],
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )


async def create_role(
    session: AsyncSession,
    current_user: CurrentUser,
    body: RoleCreate,
) -> RoleDetail:
    """Create role. roleName unique per tenant -> 409. permissionIds must exist and be active -> 400."""
    repo = RoleRepository(session)
    mp_repo = ModulePermissionRepository(session)
    rmp_repo = RoleModulePermissionRepository(session)
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if await repo.get_by_name_insensitive(tenant_id, body.roleName):
        raise HTTPException(
            status_code=409,
            detail={
                "errorCode": "ROLE_DUPLICATE_NAME",
                "message": "Role name already exists in this tenant.",
            },
        )
    for pid in body.permissionIds:
        perm = await mp_repo.get_by_id(pid)
        if perm is None or not perm.is_active:
            raise HTTPException(
                status_code=400,
                detail={
                    "errorCode": "ROLE_INVALID_PERMISSION",
                    "message": "One or more permission IDs are invalid or inactive.",
                },
            )
    role = Role(
        tenant_id=tenant_id,
        role_name=body.roleName.strip(),
        description=body.description,
        is_active=True,
        created_by=current_user.user_id,
    )
    role = await repo.create(role)
    for pid in body.permissionIds:
        rmp = RoleModulePermission(
            role_id=role.role_id,
            module_permission_id=pid,
            is_active=True,
            created_by=current_user.user_id,
        )
        await rmp_repo.create(rmp)
    await log_domain_event(
        session,
        EntityName.ROLE,
        ActionType.ROLE_CREATE,
        role.role_id,
        current_user.user_id,
        tenant_id=tenant_id,
        new_value=_role_snapshot(role),
    )
    perms, group_count = await get_role_permissions_and_group_count(session, role.role_id)
    return RoleDetail(
        roleId=role.role_id,
        roleName=role.role_name,
        description=role.description,
        tenantId=role.tenant_id,
        isActive=role.is_active,
        createdAt=role.created_at,
        updatedAt=role.updated_at,
        createdBy=role.created_by,
        updatedBy=role.updated_by,
        permissions=[
            PermissionRef(
                modulePermissionId=p.module_permission_id,
                permissionKey=p.permission_key,
                moduleName=p.module_name,
                permissionName=p.permission_name,
            )
            for p in perms
        ],
        groupCount=group_count,
    )


async def get_role_by_id(
    session: AsyncSession,
    current_user: CurrentUser,
    role_id: uuid.UUID,
) -> RoleDetail:
    """Get role by id with permissions and groupCount. 404 if not found or out-of-scope."""
    repo = RoleRepository(session)
    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if role.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    perms, group_count = await get_role_permissions_and_group_count(session, role_id)
    return RoleDetail(
        roleId=role.role_id,
        roleName=role.role_name,
        description=role.description,
        tenantId=role.tenant_id,
        isActive=role.is_active,
        createdAt=role.created_at,
        updatedAt=role.updated_at,
        createdBy=role.created_by,
        updatedBy=role.updated_by,
        permissions=[
            PermissionRef(
                modulePermissionId=p.module_permission_id,
                permissionKey=p.permission_key,
                moduleName=p.module_name,
                permissionName=p.permission_name,
            )
            for p in perms
        ],
        groupCount=group_count,
    )


async def update_role(
    session: AsyncSession,
    current_user: CurrentUser,
    role_id: uuid.UUID,
    body: RoleUpdate,
) -> RoleDetail:
    """Update role. 409 on updatedAt mismatch or duplicate name. At least one valid permission. Replace role_module_permissions."""
    repo = RoleRepository(session)
    mp_repo = ModulePermissionRepository(session)
    rmp_repo = RoleModulePermissionRepository(session)
    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if role.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    if not updated_at_matches(role.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "ROLE_CONCURRENCY", "message": "Role was updated by another user."},
        )
    for pid in body.permissionIds:
        perm = await mp_repo.get_by_id(pid)
        if perm is None or not perm.is_active:
            raise HTTPException(
                status_code=400,
                detail={
                    "errorCode": "ROLE_INVALID_PERMISSION",
                    "message": "One or more permission IDs are invalid or inactive.",
                },
            )
    old_snapshot = _role_snapshot(role)
    if body.roleName is not None:
        if await repo.get_by_name_insensitive(tenant_id, body.roleName, exclude_role_id=role_id):
            raise HTTPException(
                status_code=409,
                detail={
                    "errorCode": "ROLE_DUPLICATE_NAME",
                    "message": "Role name already exists in this tenant.",
                },
            )
        role.role_name = body.roleName.strip()
    if body.description is not None:
        role.description = body.description
    now = datetime.utcnow()
    role.updated_at = now
    role.updated_by = current_user.user_id
    await repo.update(role)
    existing_rmp = await rmp_repo.list_by_role(role_id)
    existing_ids = {r.module_permission_id for r in existing_rmp if r.is_active}
    new_ids = set(body.permissionIds)
    to_add = new_ids - existing_ids
    to_remove = existing_ids - new_ids
    for r in existing_rmp:
        if r.module_permission_id in to_remove:
            r.is_active = False
            r.updated_at = now
            r.updated_by = current_user.user_id
            await rmp_repo.update(r)
            await log_domain_event(
                session,
                EntityName.ROLE_MODULE_PERMISSION,
                ActionType.ROLE_PERMISSION_REMOVE,
                role_id,
                current_user.user_id,
                tenant_id=tenant_id,
                new_value={"role_id": str(role_id), "module_permission_id": str(r.module_permission_id)},
            )
    for pid in to_add:
        rmp = RoleModulePermission(
            role_id=role_id,
            module_permission_id=pid,
            is_active=True,
            created_by=current_user.user_id,
        )
        await rmp_repo.create(rmp)
        await log_domain_event(
            session,
            EntityName.ROLE_MODULE_PERMISSION,
            ActionType.ROLE_PERMISSION_ASSIGN,
            role_id,
            current_user.user_id,
            tenant_id=tenant_id,
            new_value={"role_id": str(role_id), "module_permission_id": str(pid)},
        )
    await log_domain_event(
        session,
        EntityName.ROLE,
        ActionType.ROLE_UPDATE,
        role_id,
        current_user.user_id,
        tenant_id=tenant_id,
        old_value=old_snapshot,
        new_value=_role_snapshot(role),
    )
    perms, group_count = await get_role_permissions_and_group_count(session, role_id)
    return RoleDetail(
        roleId=role.role_id,
        roleName=role.role_name,
        description=role.description,
        tenantId=role.tenant_id,
        isActive=role.is_active,
        createdAt=role.created_at,
        updatedAt=role.updated_at,
        createdBy=role.created_by,
        updatedBy=role.updated_by,
        permissions=[
            PermissionRef(
                modulePermissionId=p.module_permission_id,
                permissionKey=p.permission_key,
                moduleName=p.module_name,
                permissionName=p.permission_name,
            )
            for p in perms
        ],
        groupCount=group_count,
    )


async def set_role_status(
    session: AsyncSession,
    current_user: CurrentUser,
    role_id: uuid.UUID,
    body: RoleStatusUpdate,
) -> RoleDetail:
    """Activate or deactivate role. 400 with activeGroupCount if deactivation blocked by active group_roles."""
    repo = RoleRepository(session)
    role = await repo.get_by_id(role_id)
    if role is None:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    tenant_id = resolve_list_tenant_scope(current_user, None)
    if role.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "ROLE_NOT_FOUND", "message": "Role not found."})
    if not updated_at_matches(role.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "ROLE_CONCURRENCY", "message": "Role was updated by another user."},
        )
    if not body.isActive:
        active_count = await repo.count_active_group_roles(role_id)
        if active_count > 0:
            raise HTTPException(
                status_code=400,
                detail={
                    "errorCode": "ROLE_DEACTIVATE_DEPENDENCIES",
                    "message": "Cannot deactivate role while it is assigned to active groups.",
                    "details": {"activeGroupCount": active_count},
                },
            )
    old_snapshot = _role_snapshot(role)
    role.is_active = body.isActive
    now = datetime.utcnow()
    role.updated_at = now
    role.updated_by = current_user.user_id
    await repo.update(role)
    action = ActionType.ROLE_ACTIVATE if body.isActive else ActionType.ROLE_DEACTIVATE
    await log_domain_event(
        session,
        EntityName.ROLE,
        action,
        role_id,
        current_user.user_id,
        tenant_id=tenant_id,
        old_value=old_snapshot,
        new_value=_role_snapshot(role),
    )
    perms, group_count = await get_role_permissions_and_group_count(session, role_id)
    return RoleDetail(
        roleId=role.role_id,
        roleName=role.role_name,
        description=role.description,
        tenantId=role.tenant_id,
        isActive=role.is_active,
        createdAt=role.created_at,
        updatedAt=role.updated_at,
        createdBy=role.created_by,
        updatedBy=role.updated_by,
        permissions=[
            PermissionRef(
                modulePermissionId=p.module_permission_id,
                permissionKey=p.permission_key,
                moduleName=p.module_name,
                permissionName=p.permission_name,
            )
            for p in perms
        ],
        groupCount=group_count,
    )
