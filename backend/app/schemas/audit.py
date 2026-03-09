"""Audit log list response schema. Query params passed from router."""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class AuditLogListItem(BaseModel):
    """One audit log entry in list response."""

    auditId: uuid.UUID
    entityName: str
    entityId: uuid.UUID
    actionType: str
    oldValue: Optional[dict[str, Any]] = None
    newValue: Optional[dict[str, Any]] = None
    changedAt: datetime
    changedBy: uuid.UUID
    tenantId: Optional[uuid.UUID] = None
