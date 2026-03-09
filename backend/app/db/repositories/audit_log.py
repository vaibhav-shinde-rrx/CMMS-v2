"""Audit log repository: list with pagination and filters."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog


class AuditLogRepository:
    """Read-only audit log listing. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_(
        self,
        *,
        tenant_id_scope: Optional[uuid.UUID] = None,
        entity_name: Optional[str] = None,
        entity_id: Optional[uuid.UUID] = None,
        action_type: Optional[str] = None,
        changed_by: Optional[uuid.UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        tenant_id_filter: Optional[uuid.UUID] = None,
        page_number: int = 1,
        page_size: int = 20,
    ) -> tuple[list[AuditLog], int]:
        """
        List audit logs with filters. Sort: changed_at DESC.
        tenant_id_scope: when set (Tenant Admin), only rows with this tenant_id (or null).
        tenant_id_filter: when set (System Admin optional filter), only rows with this tenant_id.
        Returns (items, total_count).
        """
        base = select(AuditLog)
        count_base = select(func.count()).select_from(AuditLog)
        if tenant_id_scope is not None:
            base = base.where(AuditLog.tenant_id == tenant_id_scope)
            count_base = count_base.where(AuditLog.tenant_id == tenant_id_scope)
        if tenant_id_filter is not None:
            base = base.where(AuditLog.tenant_id == tenant_id_filter)
            count_base = count_base.where(AuditLog.tenant_id == tenant_id_filter)
        if entity_name is not None and entity_name.strip():
            base = base.where(AuditLog.entity_name == entity_name.strip())
            count_base = count_base.where(AuditLog.entity_name == entity_name.strip())
        if entity_id is not None:
            base = base.where(AuditLog.entity_id == entity_id)
            count_base = count_base.where(AuditLog.entity_id == entity_id)
        if action_type is not None and action_type.strip():
            base = base.where(AuditLog.action_type == action_type.strip())
            count_base = count_base.where(AuditLog.action_type == action_type.strip())
        if changed_by is not None:
            base = base.where(AuditLog.changed_by == changed_by)
            count_base = count_base.where(AuditLog.changed_by == changed_by)
        if start_date is not None:
            base = base.where(AuditLog.changed_at >= start_date)
            count_base = count_base.where(AuditLog.changed_at >= start_date)
        if end_date is not None:
            base = base.where(AuditLog.changed_at <= end_date)
            count_base = count_base.where(AuditLog.changed_at <= end_date)
        total_result = await self.session.execute(count_base)
        total_count = total_result.scalar_one() or 0
        base = base.order_by(AuditLog.changed_at.desc()).offset((page_number - 1) * page_size).limit(page_size)
        result = await self.session.execute(base)
        return list(result.scalars().all()), total_count
