"""UserGroupUser repository: CRUD and list by group/user; no business logic."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_group_user import UserGroupUser


class UserGroupUserRepository:
    """User group membership persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user_group_user: UserGroupUser) -> UserGroupUser:
        self.session.add(user_group_user)
        await self.session.flush()
        return user_group_user

    async def get_by_id(self, user_group_user_id: uuid.UUID) -> UserGroupUser | None:
        result = await self.session.execute(
            select(UserGroupUser).where(
                UserGroupUser.user_group_user_id == user_group_user_id
            )
        )
        return result.scalars().one_or_none()

    async def list_by_user_group(self, user_group_id: uuid.UUID) -> list[UserGroupUser]:
        result = await self.session.execute(
            select(UserGroupUser).where(
                UserGroupUser.user_group_id == user_group_id
            )
        )
        return list(result.scalars().all())

    async def list_by_user(self, user_id: uuid.UUID) -> list[UserGroupUser]:
        result = await self.session.execute(
            select(UserGroupUser).where(UserGroupUser.user_id == user_id)
        )
        return list(result.scalars().all())

    async def update(self, user_group_user: UserGroupUser) -> UserGroupUser:
        self.session.add(user_group_user)
        await self.session.flush()
        return user_group_user

    async def delete(self, user_group_user: UserGroupUser) -> None:
        await self.session.delete(user_group_user)
        await self.session.flush()
