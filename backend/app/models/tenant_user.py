"""TenantUser mapping model per LDM. Unique (tenant_id, user_id)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class TenantUser(SQLModel, table=True):
    """Tenant-User mapping. Links user to tenant."""

    __tablename__ = "tenant_users"

    tenant_user_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    tenant_id: uuid.UUID = Field(foreign_key="tenants.tenant_id")
    user_id: uuid.UUID = Field(foreign_key="users.user_id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")

