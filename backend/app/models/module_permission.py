"""ModulePermission model per LDM. Unique permission_key and (module_name, permission_name)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class ModulePermission(SQLModel, table=True):
    """Module permission master table."""

    __tablename__ = "module_permissions"

    module_permission_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    module_name: str = Field(max_length=100)
    permission_name: str = Field(max_length=50)
    permission_key: str = Field(max_length=150, unique=True)
    description: Optional[str] = Field(default=None, max_length=2**31 - 1)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
