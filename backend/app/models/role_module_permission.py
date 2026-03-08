"""RoleModulePermission mapping model per LDM. Unique (role_id, module_permission_id)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class RoleModulePermission(SQLModel, table=True):
    """Role-Permission mapping. Links role to module permission."""

    __tablename__ = "role_module_permissions"

    role_module_permission_id: uuid.UUID = Field(
        primary_key=True, default_factory=uuid.uuid4
    )
    role_id: uuid.UUID = Field(foreign_key="roles.role_id")
    module_permission_id: uuid.UUID = Field(
        foreign_key="module_permissions.module_permission_id"
    )
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
