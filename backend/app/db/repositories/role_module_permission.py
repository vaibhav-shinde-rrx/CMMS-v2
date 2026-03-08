"""RoleModulePermission repository: CRUD and list by role/permission; no business logic."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role_module_permission import RoleModulePermission


class RoleModulePermissionRepository:
    """Role-Permission mapping persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, role_module_permission: RoleModulePermission
    ) -> RoleModulePermission:
        self.session.add(role_module_permission)
        await self.session.flush()
        return role_module_permission

    async def get_by_id(
        self, role_module_permission_id: uuid.UUID
    ) -> RoleModulePermission | None:
        result = await self.session.execute(
            select(RoleModulePermission).where(
                RoleModulePermission.role_module_permission_id
                == role_module_permission_id
            )
        )
        return result.scalars().one_or_none()

    async def list_by_role(self, role_id: uuid.UUID) -> list[RoleModulePermission]:
        result = await self.session.execute(
            select(RoleModulePermission).where(
                RoleModulePermission.role_id == role_id
            )
        )
        return list(result.scalars().all())

    async def list_by_permission(
        self, module_permission_id: uuid.UUID
    ) -> list[RoleModulePermission]:
        result = await self.session.execute(
            select(RoleModulePermission).where(
                RoleModulePermission.module_permission_id == module_permission_id
            )
        )
        return list(result.scalars().all())

    async def update(
        self, role_module_permission: RoleModulePermission
    ) -> RoleModulePermission:
        self.session.add(role_module_permission)
        await self.session.flush()
        return role_module_permission

    async def delete(self, role_module_permission: RoleModulePermission) -> None:
        await self.session.delete(role_module_permission)
        await self.session.flush()
