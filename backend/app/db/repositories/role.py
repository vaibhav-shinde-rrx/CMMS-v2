"""Role repository: CRUD, list with pagination, name uniqueness, dependency count."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.group_role import GroupRole
from app.models.module_permission import ModulePermission
from app.models.role import Role
from app.models.role_module_permission import RoleModulePermission


class RoleRepository:
    """Role persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, role: Role) -> Role:
        self.session.add(role)
        await self.session.flush()
        return role

    async def get_by_id(self, role_id: uuid.UUID) -> Role | None:
        result = await self.session.execute(select(Role).where(Role.role_id == role_id))
        return result.scalars().one_or_none()

    async def get_by_name_insensitive(
        self, tenant_id: uuid.UUID, role_name: str, exclude_role_id: Optional[uuid.UUID] = None
    ) -> Role | None:
        """Case-insensitive lookup by role_name in tenant. Optionally exclude one role (for update)."""
        q = select(Role).where(
            Role.tenant_id == tenant_id,
            func.lower(Role.role_name) == role_name.strip().lower(),
        )
        if exclude_role_id is not None:
            q = q.where(Role.role_id != exclude_role_id)
        result = await self.session.execute(q)
        return result.scalars().one_or_none()

    async def list_(
        self,
        *,
        tenant_id_scope: uuid.UUID,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
        page_number: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Role], int]:
        """List roles with pagination. Sort: created_at DESC. Returns (items, total_count)."""
        base = select(Role).where(Role.tenant_id == tenant_id_scope)
        count_base = select(func.count()).select_from(Role).where(Role.tenant_id == tenant_id_scope)
        if is_active is not None:
            base = base.where(Role.is_active == is_active)
            count_base = count_base.where(Role.is_active == is_active)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            base = base.where(Role.role_name.ilike(pattern))
            count_base = count_base.where(Role.role_name.ilike(pattern))
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one() or 0
        base = base.order_by(Role.created_at.desc()).offset((page_number - 1) * page_size).limit(page_size)
        result = await self.session.execute(base)
        return list(result.scalars().all()), total_count

    async def list_by_tenant(self, tenant_id: uuid.UUID) -> list[Role]:
        result = await self.session.execute(
            select(Role).where(Role.tenant_id == tenant_id)
        )
        return list(result.scalars().all())

    async def update(self, role: Role) -> Role:
        self.session.add(role)
        await self.session.flush()
        return role

    async def delete(self, role: Role) -> None:
        await self.session.delete(role)
        await self.session.flush()

    async def count_active_group_roles(self, role_id: uuid.UUID) -> int:
        """Count active group_roles for this role (for deactivation check)."""
        q = select(func.count()).select_from(GroupRole).where(
            GroupRole.role_id == role_id,
            GroupRole.is_active.is_(True),
        )
        r = await self.session.execute(q)
        return r.scalar_one() or 0


async def get_role_permissions_and_group_count(
    session: AsyncSession,
    role_id: uuid.UUID,
) -> tuple[list[ModulePermission], int]:
    """Return (permissions assigned to this role via active role_module_permissions, count of active group_roles)."""
    rmp_result = await session.execute(
        select(RoleModulePermission)
        .where(
            RoleModulePermission.role_id == role_id,
            RoleModulePermission.is_active.is_(True),
        )
    )
    rmp_list = list(rmp_result.scalars().all())
    perm_ids = [r.module_permission_id for r in rmp_list]
    if not perm_ids:
        gr_count_q = select(func.count()).select_from(GroupRole).where(
            GroupRole.role_id == role_id,
            GroupRole.is_active.is_(True),
        )
        cnt_r = await session.execute(gr_count_q)
        return [], cnt_r.scalar_one() or 0
    perms_result = await session.execute(
        select(ModulePermission).where(
            ModulePermission.module_permission_id.in_(perm_ids),
            ModulePermission.is_active.is_(True),
        )
    )
    perms = list(perms_result.scalars().unique().all())
    gr_count_q = select(func.count()).select_from(GroupRole).where(
        GroupRole.role_id == role_id,
        GroupRole.is_active.is_(True),
    )
    cnt_r = await session.execute(gr_count_q)
    return perms, cnt_r.scalar_one() or 0
