"""User group request/response schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserGroupCreate(BaseModel):
    """POST /user-groups body. groupName unique per tenant (case-insensitive)."""

    groupName: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    roleIds: Optional[list[uuid.UUID]] = Field(None)


class UserGroupUpdate(BaseModel):
    """PUT /user-groups/{groupId} body. updatedAt: value from GET or null if never updated."""

    groupName: Optional[str] = Field(None, max_length=150)
    description: Optional[str] = None
    roleIds: Optional[list[uuid.UUID]] = Field(None)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")


class UserGroupStatusUpdate(BaseModel):
    """PATCH /user-groups/{groupId}/status body. updatedAt: value from GET or null if never updated."""

    isActive: bool = Field(...)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")


class RoleRef(BaseModel):
    """Role reference in group detail."""

    roleId: uuid.UUID
    roleName: str
    tenantId: uuid.UUID


class UserGroupListItem(BaseModel):
    """One user group in list response."""

    userGroupId: uuid.UUID
    groupName: str
    description: Optional[str] = None
    tenantId: uuid.UUID
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: uuid.UUID
    updatedBy: Optional[uuid.UUID] = None


class UserGroupDetail(BaseModel):
    """User group detail with roles and userCount."""

    userGroupId: uuid.UUID
    groupName: str
    description: Optional[str] = None
    tenantId: uuid.UUID
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: uuid.UUID
    updatedBy: Optional[uuid.UUID] = None
    roles: list[RoleRef] = Field(default_factory=list)
    userCount: int = Field(0, ge=0)
