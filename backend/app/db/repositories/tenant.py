"""Tenant repository: CRUD and list; no business logic."""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant import Tenant


class TenantRepository:
    """Tenant persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, tenant: Tenant) -> Tenant:
        self.session.add(tenant)
        await self.session.flush()
        return tenant

    async def get_by_id(self, tenant_id: uuid.UUID) -> Tenant | None:
        result = await self.session.execute(select(Tenant).where(Tenant.tenant_id == tenant_id))
        return result.scalars().one_or_none()

    async def get_by_tenant_code(self, tenant_code: str) -> Tenant | None:
        result = await self.session.execute(select(Tenant).where(Tenant.tenant_code == tenant_code))
        return result.scalars().one_or_none()

    async def list_(self, *, is_active: Optional[bool] = None) -> list[Tenant]:
        q = select(Tenant)
        if is_active is not None:
            q = q.where(Tenant.is_active == is_active)
        result = await self.session.execute(q)
        return list(result.scalars().all())

    async def update(self, tenant: Tenant) -> Tenant:
        self.session.add(tenant)
        await self.session.flush()
        return tenant

    async def delete(self, tenant: Tenant) -> None:
        await self.session.delete(tenant)
        await self.session.flush()
