"""ModulePermission repository: CRUD and list; no business logic."""

import uuid

from sqlalchemy import select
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

    async def list_(self) -> list[ModulePermission]:
        result = await self.session.execute(select(ModulePermission))
        return list(result.scalars().all())

    async def update(self, module_permission: ModulePermission) -> ModulePermission:
        self.session.add(module_permission)
        await self.session.flush()
        return module_permission

    async def delete(self, module_permission: ModulePermission) -> None:
        await self.session.delete(module_permission)
        await self.session.flush()
