"""GroupRole mapping model per LDM. Unique (user_group_id, role_id)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class GroupRole(SQLModel, table=True):
    """Group-Role mapping. Links user group to role."""

    __tablename__ = "group_roles"

    group_role_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    user_group_id: uuid.UUID = Field(foreign_key="user_groups.user_group_id")
    role_id: uuid.UUID = Field(foreign_key="roles.role_id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
