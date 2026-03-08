"""TenantUser repository: CRUD and list by tenant/user; no business logic."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant_user import TenantUser


class TenantUserRepository:
    """Tenant-User mapping persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, tenant_user: TenantUser) -> TenantUser:
        self.session.add(tenant_user)
        await self.session.flush()
        return tenant_user

    async def get_by_id(self, tenant_user_id: uuid.UUID) -> TenantUser | None:
        result = await self.session.execute(
            select(TenantUser).where(TenantUser.tenant_user_id == tenant_user_id)
        )
        return result.scalars().one_or_none()

    async def get_by_tenant_and_user(
        self, tenant_id: uuid.UUID, user_id: uuid.UUID
    ) -> TenantUser | None:
        result = await self.session.execute(
            select(TenantUser).where(
                TenantUser.tenant_id == tenant_id,
                TenantUser.user_id == user_id,
            )
        )
        return result.scalars().one_or_none()

    async def list_by_tenant(self, tenant_id: uuid.UUID) -> list[TenantUser]:
        result = await self.session.execute(
            select(TenantUser).where(TenantUser.tenant_id == tenant_id)
        )
        return list(result.scalars().all())

    async def list_by_user(self, user_id: uuid.UUID) -> list[TenantUser]:
        result = await self.session.execute(
            select(TenantUser).where(TenantUser.user_id == user_id)
        )
        return list(result.scalars().all())

    async def update(self, tenant_user: TenantUser) -> TenantUser:
        self.session.add(tenant_user)
        await self.session.flush()
        return tenant_user

    async def delete(self, tenant_user: TenantUser) -> None:
        await self.session.delete(tenant_user)
        await self.session.flush()
