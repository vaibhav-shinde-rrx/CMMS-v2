"""ModulePermission repository: CRUD and list with pagination, search, isActive."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.module_permission import ModulePermission


class ModulePermissionRepository:
    """Module permission persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, module_permission: ModulePermission) -> ModulePermission:
        self.session.add(module_permission)
        await self.session.flush()
        return module_permission

    async def get_by_id(self, module_permission_id: uuid.UUID) -> ModulePermission | None:
        result = await self.session.execute(
            select(ModulePermission).where(
                ModulePermission.module_permission_id == module_permission_id
            )
        )
        return result.scalars().one_or_none()

    async def get_by_permission_key(self, permission_key: str) -> ModulePermission | None:
        result = await self.session.execute(
            select(ModulePermission).where(
                ModulePermission.permission_key == permission_key
            )
        )
        return result.scalars().one_or_none()

    async def list_(
        self,
        *,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
        page_number: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ModulePermission], int]:
        """List with pagination, search (moduleName or permissionKey ILIKE), isActive. Sort: created_at DESC."""
        base = select(ModulePermission)
        count_base = select(func.count()).select_from(ModulePermission)
        if is_active is not None:
            base = base.where(ModulePermission.is_active == is_active)
            count_base = count_base.where(ModulePermission.is_active == is_active)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            base = base.where(
                (ModulePermission.module_name.ilike(pattern))
                | (ModulePermission.permission_key.ilike(pattern))
            )
            count_base = count_base.where(
                (ModulePermission.module_name.ilike(pattern))
                | (ModulePermission.permission_key.ilike(pattern))
            )
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one() or 0
        base = base.order_by(ModulePermission.created_at.desc()).offset((page_number - 1) * page_size).limit(page_size)
        result = await self.session.execute(base)
        return list(result.scalars().all()), total_count

    async def list_all(self) -> list[ModulePermission]:
        result = await self.session.execute(select(ModulePermission))
        return list(result.scalars().all())

    async def update(self, module_permission: ModulePermission) -> ModulePermission:
        self.session.add(module_permission)
        await self.session.flush()
        return module_permission

    async def delete(self, module_permission: ModulePermission) -> None:
        await self.session.delete(module_permission)
        await self.session.flush()
