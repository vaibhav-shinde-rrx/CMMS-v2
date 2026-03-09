"""Audit logs router: GET /audit-logs. Tenant-scoped for Tenant Admin; System Admin sees all or filter by tenantId."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, require_permission
from app.db.session import get_session
from app.schemas.audit import AuditLogListItem
from app.schemas.pagination import PaginatedResponse
from app.services.audit_service import list_audit_logs

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get("", response_model=PaginatedResponse[AuditLogListItem])
async def list_audit_logs_route(
    current_user: CurrentUser = require_permission("TENANT_VIEW"),
    session: AsyncSession = Depends(get_session),
    pageNumber: int = Query(..., ge=1),
    pageSize: int = Query(..., ge=1, le=100),
    entityName: Optional[str] = Query(None),
    entityId: Optional[uuid.UUID] = Query(None),
    actionType: Optional[str] = Query(None),
    changedBy: Optional[uuid.UUID] = Query(None),
    startDate: Optional[datetime] = Query(None),
    endDate: Optional[datetime] = Query(None),
    tenantId: Optional[uuid.UUID] = Query(None),
) -> PaginatedResponse[AuditLogListItem]:
    """List audit logs. Tenant Admin: only their tenant. System Admin: all or filter by tenantId."""
    return await list_audit_logs(
        session,
        current_user,
        page_number=pageNumber,
        page_size=pageSize,
        entity_name=entityName,
        entity_id=entityId,
        action_type=actionType,
        changed_by=changedBy,
        start_date=startDate,
        end_date=endDate,
        tenant_id_filter=tenantId,
    )
