"""Role request/response schemas. permissionIds must exist and be active (create/update)."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RoleCreate(BaseModel):
    """POST /roles body. roleName unique per tenant; at least one permissionId (valid and active)."""

    roleName: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    permissionIds: list[uuid.UUID] = Field(..., min_length=1)


class RoleUpdate(BaseModel):
    """PUT /roles/{roleId} body. updatedAt required. At least one permissionId."""
    

    roleName: Optional[str] = Field(None, max_length=150)
    description: Optional[str] = None
    permissionIds: list[uuid.UUID] = Field(..., min_length=1)
    updatedAt: Optional[datetime] = Field(...)


class RoleStatusUpdate(BaseModel):
    """PATCH /roles/{roleId}/status body."""

    isActive: bool = Field(...)
    updatedAt: Optional[datetime] = Field(...)


class PermissionRef(BaseModel):
    """Permission reference in role detail."""

    modulePermissionId: uuid.UUID
    permissionKey: str
    moduleName: str
    permissionName: str


class RoleListItem(BaseModel):
    """One role in list response."""

    roleId: uuid.UUID
    roleName: str
    description: Optional[str] = None
    tenantId: uuid.UUID
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: uuid.UUID
    updatedBy: Optional[uuid.UUID] = None


class RoleDetail(BaseModel):
    """Role detail with permissions and groupCount."""

    roleId: uuid.UUID
    roleName: str
    description: Optional[str] = None
    tenantId: uuid.UUID
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: uuid.UUID
    updatedBy: Optional[uuid.UUID] = None
    permissions: list[PermissionRef] = Field(default_factory=list)
    groupCount: int = Field(0, ge=0)
