"""Role model per LDM. Unique (tenant_id, role_name) enforced in migration."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Role(SQLModel, table=True):
    """Role table. Scoped to tenant."""

    __tablename__ = "roles"

    role_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    tenant_id: uuid.UUID = Field(foreign_key="tenants.tenant_id")
    role_name: str = Field(max_length=150)
    description: Optional[str] = Field(default=None, max_length=2**31 - 1)
    is_system_role: bool = Field(default=False)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
