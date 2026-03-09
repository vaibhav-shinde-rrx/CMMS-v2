"""Idempotent seed: bootstrap tenant, System Admin role/user/group, minimal MODULE_PERMISSIONS."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models import (
    GroupRole,
    ModulePermission,
    Role,
    RoleModulePermission,
    Tenant,
    TenantUser,
    User,
    UserGroup,
    UserGroupUser,
)

# Seed constants (get-or-create keys)
# Seed password must be at most 72 bytes UTF-8 (bcrypt limit). "SystemPass1!" is 12 bytes.
# Email must be validator-acceptable (login API uses EmailStr) so e.g. real format; changed from system@system.local (see spec 006).
SYSTEM_EMAIL = "vaibhavshinderrx@gmail.com"
TENANT_CODE = "SYSTEM"
TENANT_NAME = "System"
ROLE_NAME = "System Admin"
GROUP_NAME = "System Admins"

# Minimal MODULE_PERMISSIONS per FRD: module_NAME_PERMISSION for TENANT, USER, GROUP, ROLE
MODULES = ("TENANT", "USER", "GROUP", "ROLE")
PERMISSIONS = ("VIEW", "CREATE", "UPDATE", "STATUS")


async def seed(session: AsyncSession) -> None:
    """Run idempotent seed. Safe to call on every startup; no duplicate inserts."""
    # 1. System user (created_by NULL)
    user_result = await session.execute(select(User).where(User.email == SYSTEM_EMAIL))
    system_user = user_result.scalars().one_or_none()
    if system_user is None:
        system_user = User(
            email=SYSTEM_EMAIL,
            first_name="System",
            last_name="Admin",
            is_system_user=True,
            auth_provider="LOCAL",
            password_hash=hash_password("SystemPass1!"),
        )
        session.add(system_user)
        await session.flush()
    elif system_user.password_hash is None:
        system_user.password_hash = hash_password("SystemPass1!")
        session.add(system_user)
        await session.flush()

    # 2. Bootstrap tenant
    tenant_result = await session.execute(
        select(Tenant).where(Tenant.tenant_code == TENANT_CODE)
    )
    tenant = tenant_result.scalars().one_or_none()
    if tenant is None:
        tenant = Tenant(
            tenant_name=TENANT_NAME,
            tenant_code=TENANT_CODE,
            primary_contact_name="System",
            primary_contact_email=SYSTEM_EMAIL,
            primary_contact_phone="",
            created_by=system_user.user_id,
        )
        session.add(tenant)
        await session.flush()

    # 3. System Admin role
    role_result = await session.execute(
        select(Role).where(
            Role.tenant_id == tenant.tenant_id, Role.role_name == ROLE_NAME
        )
    )
    role = role_result.scalars().one_or_none()
    if role is None:
        role = Role(
            tenant_id=tenant.tenant_id,
            role_name=ROLE_NAME,
            is_system_role=True,
            created_by=system_user.user_id,
        )
        session.add(role)
        await session.flush()

    # 4. System Admins group
    group_result = await session.execute(
        select(UserGroup).where(
            UserGroup.tenant_id == tenant.tenant_id,
            UserGroup.group_name == GROUP_NAME,
        )
    )
    group = group_result.scalars().one_or_none()
    if group is None:
        group = UserGroup(
            tenant_id=tenant.tenant_id,
            group_name=GROUP_NAME,
            created_by=system_user.user_id,
        )
        session.add(group)
        await session.flush()

    # 5. TenantUser
    tu_result = await session.execute(
        select(TenantUser).where(
            TenantUser.tenant_id == tenant.tenant_id,
            TenantUser.user_id == system_user.user_id,
        )
    )
    if tu_result.scalars().one_or_none() is None:
        session.add(
            TenantUser(
                tenant_id=tenant.tenant_id,
                user_id=system_user.user_id,
                created_by=system_user.user_id,
            )
        )
        await session.flush()

    # 6. UserGroupUser
    ugu_result = await session.execute(
        select(UserGroupUser).where(
            UserGroupUser.user_group_id == group.user_group_id,
            UserGroupUser.user_id == system_user.user_id,
        )
    )
    if ugu_result.scalars().one_or_none() is None:
        session.add(
            UserGroupUser(
                user_group_id=group.user_group_id,
                user_id=system_user.user_id,
                created_by=system_user.user_id,
            )
        )
        await session.flush()

    # 7. GroupRole
    gr_result = await session.execute(
        select(GroupRole).where(
            GroupRole.user_group_id == group.user_group_id,
            GroupRole.role_id == role.role_id,
        )
    )
    if gr_result.scalars().one_or_none() is None:
        session.add(
            GroupRole(
                user_group_id=group.user_group_id,
                role_id=role.role_id,
                created_by=system_user.user_id,
            )
        )
        await session.flush()

    # 8. ModulePermission (16 rows)
    permission_keys = [
        f"{mod}_{perm}" for mod in MODULES for perm in PERMISSIONS
    ]
    module_permission_ids: list[uuid.UUID] = []
    for key in permission_keys:
        parts = key.split("_", 1)
        module_name = parts[0]
        permission_name = parts[1] if len(parts) > 1 else key
        mp_result = await session.execute(
            select(ModulePermission).where(
                ModulePermission.permission_key == key
            )
        )
        mp = mp_result.scalars().one_or_none()
        if mp is None:
            mp = ModulePermission(
                module_name=module_name,
                permission_name=permission_name,
                permission_key=key,
                created_by=system_user.user_id,
            )
            session.add(mp)
            await session.flush()
        module_permission_ids.append(mp.module_permission_id)

    # 9. RoleModulePermission (link System Admin role to each permission)
    for module_permission_id in module_permission_ids:
        rmp_result = await session.execute(
            select(RoleModulePermission).where(
                RoleModulePermission.role_id == role.role_id,
                RoleModulePermission.module_permission_id
                == module_permission_id,
            )
        )
        if rmp_result.scalars().one_or_none() is None:
            session.add(
                RoleModulePermission(
                    role_id=role.role_id,
                    module_permission_id=module_permission_id,
                    created_by=system_user.user_id,
                )
            )
    await session.flush()
