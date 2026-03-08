"""UserGroup repository: CRUD and list by tenant; no business logic."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_group import UserGroup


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
