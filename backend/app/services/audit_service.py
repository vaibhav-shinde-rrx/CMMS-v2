"""Audit log writes for auth and other domain events. Never store password or hash in old_value/new_value."""

import uuid
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.models.enums import ActionType, EntityName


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
