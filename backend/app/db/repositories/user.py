"""User repository: CRUD, list by tenant with pagination, get with groups and derived roles."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.group_role import GroupRole
from app.models.tenant_user import TenantUser
from app.models.user import User
from app.models.user_group import UserGroup
from app.models.user_group_user import UserGroupUser
from app.models.role import Role


class UserRepository:
    """User persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        return user

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.session.execute(select(User).where(User.user_id == user_id))
        return result.scalars().one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalars().one_or_none()

    async def get_by_email_insensitive(self, email: str) -> User | None:
        """Case-insensitive email lookup for duplicate check."""
        result = await self.session.execute(
            select(User).where(func.lower(User.email) == email.strip().lower())
        )
        return result.scalars().one_or_none()

    async def list_by_tenant(
        self,
        tenant_id: uuid.UUID,
        *,
        page_number: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
        group_id: Optional[uuid.UUID] = None,
    ) -> tuple[list[User], int]:
        """
        List users that have tenant_users.tenant_id = tenant_id.
        Optional filter by group (user_group_users), search (first_name, last_name, email), is_active.
        Returns (items, total_count). Sort: created_at DESC.
        """
        # Subquery or join: User -> TenantUser (tenant_id = X)
        base = (
            select(User)
            .join(TenantUser, (TenantUser.user_id == User.user_id) & (TenantUser.tenant_id == tenant_id))
        )
        count_base = (
            select(func.count(func.distinct(User.user_id)))
            .select_from(User)
            .join(TenantUser, (TenantUser.user_id == User.user_id) & (TenantUser.tenant_id == tenant_id))
        )
        if group_id is not None:
            base = base.join(
                UserGroupUser,
                (UserGroupUser.user_id == User.user_id)
                & (UserGroupUser.user_group_id == group_id)
                & (UserGroupUser.is_active.is_(True)),
            )
            count_base = count_base.join(
                UserGroupUser,
                (UserGroupUser.user_id == User.user_id)
                & (UserGroupUser.user_group_id == group_id)
                & (UserGroupUser.is_active.is_(True)),
            )
        if is_active is not None:
            base = base.where(User.is_active == is_active)
            count_base = count_base.where(User.is_active == is_active)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            base = base.where(
                (User.first_name.ilike(pattern))
                | (User.last_name.ilike(pattern))
                | (User.email.ilike(pattern))
            )
            count_base = count_base.where(
                (User.first_name.ilike(pattern))
                | (User.last_name.ilike(pattern))
                | (User.email.ilike(pattern))
            )
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one() or 0
        base = base.order_by(User.created_at.desc()).distinct()
        offset = (page_number - 1) * page_size
        base = base.offset(offset).limit(page_size)
        result = await self.session.execute(base)
        users = list(result.scalars().unique().all())
        return users, total_count

    async def update(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        return user

    async def delete(self, user: User) -> None:
        await self.session.delete(user)
        await self.session.flush()


async def get_user_groups_and_derived_roles(
    session: AsyncSession,
    user_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> tuple[list[UserGroup], list[Role]]:
    """
    For a user in a tenant: list assigned groups (user_group_users -> user_groups where tenant_id)
    and derived roles (those groups' roles via group_roles). Returns (groups, distinct roles).
    """
    # User's group memberships in this tenant (active)
    ugu_ug = (
        select(UserGroup)
        .join(
            UserGroupUser,
            (UserGroupUser.user_group_id == UserGroup.user_group_id)
            & (UserGroupUser.user_id == user_id)
            & (UserGroupUser.is_active.is_(True)),
        )
        .where(UserGroup.tenant_id == tenant_id, UserGroup.is_active.is_(True))
    )
    gr_result = await session.execute(ugu_ug)
    groups = list(gr_result.scalars().unique().all())
    if not groups:
        return groups, []
    group_ids = [g.user_group_id for g in groups]
    # Roles linked to these groups (active group_roles -> active roles)
    roles_stmt = (
        select(Role)
        .join(GroupRole, (GroupRole.role_id == Role.role_id) & (GroupRole.is_active.is_(True)))
        .where(
            GroupRole.user_group_id.in_(group_ids),
            Role.is_active.is_(True),
        )
        .distinct()
    )
    roles_result = await session.execute(roles_stmt)
    roles = list(roles_result.scalars().unique().all())
    return groups, roles
