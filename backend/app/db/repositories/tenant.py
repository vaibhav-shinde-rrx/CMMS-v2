"""Tenant repository: CRUD, list with pagination, dependency counts."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role
from app.models.tenant import Tenant
from app.models.tenant_user import TenantUser
from app.models.user_group import UserGroup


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

    async def get_by_name_insensitive(self, tenant_name: str, exclude_tenant_id: Optional[uuid.UUID] = None) -> Tenant | None:
        """Case-insensitive lookup by tenant_name. Optionally exclude one tenant_id (for update)."""
        q = select(Tenant).where(func.lower(Tenant.tenant_name) == tenant_name.strip().lower())
        if exclude_tenant_id is not None:
            q = q.where(Tenant.tenant_id != exclude_tenant_id)
        result = await self.session.execute(q)
        return result.scalars().one_or_none()

    async def list_(
        self,
        *,
        tenant_id_scope: Optional[uuid.UUID] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
        page_number: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Tenant], int]:
        """
        List tenants with pagination. Default sort CreatedAt DESC.
        tenant_id_scope: when set (Tenant Admin), filter to this tenant only.
        is_active: None = active only (default per FRD §5.1.3); True/False for explicit filter.
        search: optional ILIKE on tenant_name.
        Returns (items, total_count).
        """
        base = select(Tenant)
        count_base = select(func.count()).select_from(Tenant)
        if tenant_id_scope is not None:
            base = base.where(Tenant.tenant_id == tenant_id_scope)
            count_base = count_base.where(Tenant.tenant_id == tenant_id_scope)
        if is_active is not None:
            base = base.where(Tenant.is_active == is_active)
            count_base = count_base.where(Tenant.is_active == is_active)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            base = base.where(Tenant.tenant_name.ilike(pattern))
            count_base = count_base.where(Tenant.tenant_name.ilike(pattern))
        base = base.order_by(Tenant.created_at.desc())
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one()
        offset = (page_number - 1) * page_size
        base = base.offset(offset).limit(page_size)
        result = await self.session.execute(base)
        return list(result.scalars().all()), total_count

    async def update(self, tenant: Tenant) -> Tenant:
        self.session.add(tenant)
        await self.session.flush()
        return tenant

    async def delete(self, tenant: Tenant) -> None:
        await self.session.delete(tenant)
        await self.session.flush()

    async def count_active_users(self, tenant_id: uuid.UUID) -> int:
        """Count active tenant_users for this tenant (for deactivation check)."""
        q = select(func.count()).select_from(TenantUser).where(
            TenantUser.tenant_id == tenant_id,
            TenantUser.is_active.is_(True),
        )
        r = await self.session.execute(q)
        return r.scalar_one() or 0

    async def count_active_user_groups(self, tenant_id: uuid.UUID) -> int:
        """Count active user_groups for this tenant."""
        q = select(func.count()).select_from(UserGroup).where(
            UserGroup.tenant_id == tenant_id,
            UserGroup.is_active.is_(True),
        )
        r = await self.session.execute(q)
        return r.scalar_one() or 0

    async def count_active_roles(self, tenant_id: uuid.UUID) -> int:
        """Count active roles for this tenant."""
        q = select(func.count()).select_from(Role).where(
            Role.tenant_id == tenant_id,
            Role.is_active.is_(True),
        )
        r = await self.session.execute(q)
        return r.scalar_one() or 0
