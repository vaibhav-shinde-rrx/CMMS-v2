"""UserGroupUser mapping model per LDM. Unique (user_group_id, user_id)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class UserGroupUser(SQLModel, table=True):
    """User group membership. Links user to user group."""

    __tablename__ = "user_group_users"

    user_group_user_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    user_group_id: uuid.UUID = Field(foreign_key="user_groups.user_group_id")
    user_id: uuid.UUID = Field(foreign_key="users.user_id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: uuid.UUID = Field(foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
