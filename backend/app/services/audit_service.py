"""Audit log writes and list. Never store password or hash in old_value/new_value."""

import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.repositories.audit_log import AuditLogRepository
from app.models.audit_log import AuditLog
from app.models.enums import ActionType, EntityName
from app.schemas.audit import AuditLogListItem
from app.schemas.pagination import PaginatedResponse


async def log_domain_event(
    session: AsyncSession,
    entity_name: EntityName,
    action_type: ActionType,
    entity_id: uuid.UUID,
    changed_by: uuid.UUID,
    *,
    tenant_id: Optional[uuid.UUID] = None,
    old_value: Optional[dict[str, Any]] = None,
    new_value: Optional[dict[str, Any]] = None,
) -> AuditLog:
    """
    Write one row to audit_log for a domain event (tenants, users, groups, roles, permissions).

    Caller MUST ensure old_value and new_value never contain password, password_hash, or any credential.
    Uses LDM canonical ActionType and EntityName only.
    """
    row = AuditLog(
        action_type=action_type.value,
        entity_name=entity_name.value,
        entity_id=entity_id,
        changed_by=changed_by,
        tenant_id=tenant_id,
        old_value=old_value,
        new_value=new_value,
    )
    session.add(row)
    await session.flush()
    return row


async def log_auth_event(
    session: AsyncSession,
    action_type: ActionType,
    entity_id: uuid.UUID,
    changed_by: uuid.UUID,
    *,
    tenant_id: Optional[uuid.UUID] = None,
    old_value: Optional[dict[str, Any]] = None,
    new_value: Optional[dict[str, Any]] = None,
) -> AuditLog:
    """
    Write one row to audit_log for an auth event (USER_LOGIN, USER_LOGIN_FAILED, USER_LOGOUT, USER_PASSWORD_CHANGE).

    Caller MUST ensure old_value and new_value never contain password, password_hash, or any credential.
    """
    row = AuditLog(
        action_type=action_type.value,
        entity_name=EntityName.USER.value,
        entity_id=entity_id,
        changed_by=changed_by,
        tenant_id=tenant_id,
        old_value=old_value,
        new_value=new_value,
    )
    session.add(row)
    await session.flush()
    return row


async def list_audit_logs(
    session: AsyncSession,
    current_user: CurrentUser,
    page_number: int,
    page_size: int,
    entity_name: Optional[str] = None,
    entity_id: Optional[uuid.UUID] = None,
    action_type: Optional[str] = None,
    changed_by: Optional[uuid.UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    tenant_id_filter: Optional[uuid.UUID] = None,
) -> PaginatedResponse[AuditLogListItem]:
    """
    List audit logs. Tenant Admin: only JWT tenant_id. System Admin: all, or filter by tenantId.
    """
    tenant_id_scope: Optional[uuid.UUID] = None
    if not current_user.is_system_user:
        tenant_id_scope = current_user.tenant_id
        tenant_id_filter = None
    repo = AuditLogRepository(session)
    items, total_count = await repo.list_(
        tenant_id_scope=tenant_id_scope,
        entity_name=entity_name,
        entity_id=entity_id,
        action_type=action_type,
        changed_by=changed_by,
        start_date=start_date,
        end_date=end_date,
        tenant_id_filter=tenant_id_filter,
        page_number=page_number,
        page_size=page_size,
    )
    total_pages = (total_count + page_size - 1) // page_size if page_size else 0
    return PaginatedResponse(
        items=[
            AuditLogListItem(
                auditId=r.audit_id,
                entityName=r.entity_name,
                entityId=r.entity_id,
                actionType=r.action_type,
                oldValue=r.old_value,
                newValue=r.new_value,
                changedAt=r.changed_at,
                changedBy=r.changed_by,
                tenantId=r.tenant_id,
            )
            for r in items
        ],
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )
