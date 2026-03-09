"""Permission list response schema. Read-only catalog; System Admin only."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PermissionListItem(BaseModel):
    """One module permission in list response."""

    modulePermissionId: uuid.UUID
    moduleName: str
    permissionName: str
    permissionKey: str
    description: Optional[str] = None
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: uuid.UUID
    updatedBy: Optional[uuid.UUID] = None
