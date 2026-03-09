"""UserGroup repository: CRUD, list with pagination, name uniqueness, dependency count."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.group_role import GroupRole
from app.models.role import Role
from app.models.user_group import UserGroup
from app.models.user_group_user import UserGroupUser


class UserGroupRepository:
    """User group persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user_group: UserGroup) -> UserGroup:
        self.session.add(user_group)
        await self.session.flush()
        return user_group

    async def get_by_id(self, user_group_id: uuid.UUID) -> UserGroup | None:
        result = await self.session.execute(
            select(UserGroup).where(UserGroup.user_group_id == user_group_id)
        )
        return result.scalars().one_or_none()

    async def get_by_name_insensitive(
        self, tenant_id: uuid.UUID, group_name: str, exclude_group_id: Optional[uuid.UUID] = None
    ) -> UserGroup | None:
        """Case-insensitive lookup by group_name in tenant. Optionally exclude one group (for update)."""
        q = select(UserGroup).where(
            UserGroup.tenant_id == tenant_id,
            func.lower(UserGroup.group_name) == group_name.strip().lower(),
        )
        if exclude_group_id is not None:
            q = q.where(UserGroup.user_group_id != exclude_group_id)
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
    ) -> tuple[list[UserGroup], int]:
        """List user groups with pagination. Sort: created_at DESC. Returns (items, total_count)."""
        base = select(UserGroup).where(UserGroup.tenant_id == tenant_id_scope)
        count_base = select(func.count()).select_from(UserGroup).where(UserGroup.tenant_id == tenant_id_scope)
        if is_active is not None:
            base = base.where(UserGroup.is_active == is_active)
            count_base = count_base.where(UserGroup.is_active == is_active)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            base = base.where(UserGroup.group_name.ilike(pattern))
            count_base = count_base.where(UserGroup.group_name.ilike(pattern))
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one() or 0
        base = base.order_by(UserGroup.created_at.desc()).offset((page_number - 1) * page_size).limit(page_size)
        result = await self.session.execute(base)
        return list(result.scalars().all()), total_count

    async def list_by_tenant(self, tenant_id: uuid.UUID) -> list[UserGroup]:
        result = await self.session.execute(
            select(UserGroup).where(UserGroup.tenant_id == tenant_id)
        )
        return list(result.scalars().all())

    async def update(self, user_group: UserGroup) -> UserGroup:
        self.session.add(user_group)
        await self.session.flush()
        return user_group

    async def delete(self, user_group: UserGroup) -> None:
        await self.session.delete(user_group)
        await self.session.flush()

    async def count_active_user_group_users(self, user_group_id: uuid.UUID) -> int:
        """Count active user_group_users for this group (for deactivation check)."""
        q = select(func.count()).select_from(UserGroupUser).where(
            UserGroupUser.user_group_id == user_group_id,
            UserGroupUser.is_active.is_(True),
        )
        r = await self.session.execute(q)
        return r.scalar_one() or 0


async def get_group_roles_and_user_count(
    session: AsyncSession,
    user_group_id: uuid.UUID,
) -> tuple[list[Role], int]:
    """Return (roles assigned to this group via active group_roles, count of active user_group_users)."""
    gr_result = await session.execute(
        select(GroupRole)
        .where(
            GroupRole.user_group_id == user_group_id,
            GroupRole.is_active.is_(True),
        )
    )
    group_roles = list(gr_result.scalars().all())
    role_ids = [gr.role_id for gr in group_roles]
    if not role_ids:
        count_q = select(func.count()).select_from(UserGroupUser).where(
            UserGroupUser.user_group_id == user_group_id,
            UserGroupUser.is_active.is_(True),
        )
        cnt_r = await session.execute(count_q)
        return [], cnt_r.scalar_one() or 0
    roles_result = await session.execute(select(Role).where(Role.role_id.in_(role_ids), Role.is_active.is_(True)))
    roles = list(roles_result.scalars().unique().all())
    count_q = select(func.count()).select_from(UserGroupUser).where(
        UserGroupUser.user_group_id == user_group_id,
        UserGroupUser.is_active.is_(True),
    )
    cnt_r = await session.execute(count_q)
    return roles, cnt_r.scalar_one() or 0
