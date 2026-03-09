"""Permissions router: GET /permissions (System Admin only). Read-only catalog."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, get_current_user
from app.db.session import get_session
from app.schemas.pagination import PaginatedResponse
from app.schemas.permission import PermissionListItem
from app.services.permission_service import list_permissions

router = APIRouter(prefix="/permissions", tags=["permissions"])


@router.get("", response_model=PaginatedResponse[PermissionListItem])
async def list_permissions_route(
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    search: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
) -> PaginatedResponse[PermissionListItem]:
    """List module permissions. System Admin only; 403 for non–System Admin."""
    if not current_user.is_system_user:
        raise HTTPException(
            status_code=403,
            detail={
                "errorCode": "PERMISSION_DENIED",
                "message": "Only System Administrators can access the permission catalog.",
            },
        )
    return await list_permissions(
        session,
        page_number=pageNumber,
        page_size=pageSize,
        search=search,
        is_active=isActive,
    )
