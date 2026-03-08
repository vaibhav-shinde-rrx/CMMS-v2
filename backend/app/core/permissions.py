"""Resolve effective permission keys for a user in a tenant via group/role chain."""

import uuid
from sqlalchemy import distinct, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.group_role import GroupRole
from app.models.module_permission import ModulePermission
from app.models.role import Role
from app.models.role_module_permission import RoleModulePermission
from app.models.tenant import Tenant
from app.models.tenant_user import TenantUser
from app.models.user_group import UserGroup
from app.models.user_group_user import UserGroupUser


async def resolve_permissions_for_user_in_tenant(
    session: AsyncSession,
    user_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> list[str]:
    """
    Return distinct permission_key values for the user in the given tenant.

    Ensures user has an active tenant_users row for tenant_id and tenant is active,
    then walks: user_group_users (active) -> user_groups (active, same tenant) ->
    group_roles (active) -> roles (active) -> role_module_permissions (active) ->
    module_permissions (active) -> permission_key.

    Returns empty list if user is not in tenant or no permissions.
    """
    stmt = (
        select(distinct(ModulePermission.permission_key))
        .join(
            RoleModulePermission,
            (RoleModulePermission.module_permission_id == ModulePermission.module_permission_id)
            & (RoleModulePermission.is_active.is_(True)),
        )
        .join(
            Role,
            (Role.role_id == RoleModulePermission.role_id) & (Role.is_active.is_(True)),
        )
        .join(
            GroupRole,
            (GroupRole.role_id == Role.role_id) & (GroupRole.is_active.is_(True)),
        )
        .join(
            UserGroup,
            (UserGroup.user_group_id == GroupRole.user_group_id)
            & (UserGroup.tenant_id == tenant_id)
            & (UserGroup.is_active.is_(True)),
        )
        .join(
            UserGroupUser,
            (UserGroupUser.user_group_id == UserGroup.user_group_id)
            & (UserGroupUser.user_id == user_id)
            & (UserGroupUser.is_active.is_(True)),
        )
        .where(ModulePermission.is_active.is_(True))
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def user_has_tenant_access(
    session: AsyncSession,
    user_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> bool:
    """Return True if user has active tenant_users row and tenant is active."""
    stmt = (
        select(1)
        .select_from(TenantUser)
        .join(Tenant, (Tenant.tenant_id == TenantUser.tenant_id) & (Tenant.is_active.is_(True)))
        .where(
            TenantUser.user_id == user_id,
            TenantUser.tenant_id == tenant_id,
            TenantUser.is_active.is_(True),
        )
    )
    result = await session.execute(stmt)
    return result.scalars().first() is not None
