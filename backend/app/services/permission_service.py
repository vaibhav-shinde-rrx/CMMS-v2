"""Permission list service. System Admin only (enforced in router)."""

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.module_permission import ModulePermissionRepository
from app.schemas.pagination import PaginatedResponse
from app.schemas.permission import PermissionListItem


async def list_permissions(
    session: AsyncSession,
    page_number: int,
    page_size: int,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> PaginatedResponse[PermissionListItem]:
    """List module permissions with pagination. Caller must be System Admin (router enforces)."""
    repo = ModulePermissionRepository(session)
    items, total_count = await repo.list_(
        search=search,
        is_active=is_active,
        page_number=page_number,
        page_size=page_size,
    )
    total_pages = (total_count + page_size - 1) // page_size if page_size else 0
    return PaginatedResponse(
        items=[
            PermissionListItem(
                modulePermissionId=p.module_permission_id,
                moduleName=p.module_name,
                permissionName=p.permission_name,
                permissionKey=p.permission_key,
                description=p.description,
                isActive=p.is_active,
                createdAt=p.created_at,
                updatedAt=p.updated_at,
                createdBy=p.created_by,
                updatedBy=p.updated_by,
            )
            for p in items
        ],
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )
