"""GroupRole repository: CRUD and list by group/role; no business logic."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.group_role import GroupRole


class GroupRoleRepository:
    """Group-Role mapping persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, group_role: GroupRole) -> GroupRole:
        self.session.add(group_role)
        await self.session.flush()
        return group_role

    async def get_by_id(self, group_role_id: uuid.UUID) -> GroupRole | None:
        result = await self.session.execute(
            select(GroupRole).where(GroupRole.group_role_id == group_role_id)
        )
        return result.scalars().one_or_none()

    async def list_by_user_group(self, user_group_id: uuid.UUID) -> list[GroupRole]:
        result = await self.session.execute(
            select(GroupRole).where(GroupRole.user_group_id == user_group_id)
        )
        return list(result.scalars().all())

    async def list_by_role(self, role_id: uuid.UUID) -> list[GroupRole]:
        result = await self.session.execute(
            select(GroupRole).where(GroupRole.role_id == role_id)
        )
        return list(result.scalars().all())

    async def update(self, group_role: GroupRole) -> GroupRole:
        self.session.add(group_role)
        await self.session.flush()
        return group_role

    async def delete(self, group_role: GroupRole) -> None:
        await self.session.delete(group_role)
        await self.session.flush()
