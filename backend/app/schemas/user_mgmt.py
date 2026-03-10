"""User management request/response schemas. No password or hash in responses. FRD §5.0.5 password rules."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


def _validate_password_complexity(password: str) -> None:
    """FRD §5.0.5: min 8, 1 upper, 1 lower, 1 digit, 1 special. Raises ValueError with message."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    if not any(c.isupper() for c in password):
        raise ValueError("Password must contain at least one uppercase letter.")
    if not any(c.islower() for c in password):
        raise ValueError("Password must contain at least one lowercase letter.")
    if not any(c.isdigit() for c in password):
        raise ValueError("Password must contain at least one digit.")
    special = "!@#$%^&*()_+-=[]{}|;:',.<>?/`~"
    if not any(c in special for c in password):
        raise ValueError("Password must contain at least one special character.")


class UserCreate(BaseModel):
    """POST /users body. tenantId and at least one groupId required."""

    firstName: str = Field(..., min_length=1, max_length=100)
    lastName: Optional[str] = Field(None, max_length=100)
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=1)
    tenantId: uuid.UUID = Field(...)
    groupIds: list[uuid.UUID] = Field(..., min_length=1)

    @field_validator("password")
    @classmethod
    def password_complexity(cls, v: str) -> str:
        _validate_password_complexity(v)
        return v


class UserUpdate(BaseModel):
    """PUT /users/{userId} body. Email immutable; at least one groupId. updatedAt: value from GET or null if never updated."""

    firstName: Optional[str] = Field(None, max_length=100)
    lastName: Optional[str] = Field(None, max_length=100)
    groupIds: list[uuid.UUID] = Field(..., min_length=1)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")


class UserStatusUpdate(BaseModel):
    """PATCH /users/{userId}/status body. updatedAt: value from GET or null if never updated."""

    isActive: bool = Field(...)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")


class UserListItem(BaseModel):
    """One user in list response. No password/hash."""

    userId: uuid.UUID
    firstName: str
    lastName: Optional[str] = None
    email: str
    isActive: bool
    tenantId: uuid.UUID
    createdAt: datetime
    updatedAt: Optional[datetime] = None


class GroupRef(BaseModel):
    """Assigned group reference in user detail."""

    userGroupId: uuid.UUID
    groupName: str
    tenantId: uuid.UUID


class DerivedRoleRef(BaseModel):
    """Derived role (via group) in user detail. Read-only."""

    roleId: uuid.UUID
    roleName: str
    tenantId: uuid.UUID


class UserDetail(BaseModel):
    """User detail with groups and derived roles. No password/hash."""

    userId: uuid.UUID
    firstName: str
    lastName: Optional[str] = None
    email: str
    isActive: bool
    tenantId: uuid.UUID
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    groups: list[GroupRef] = Field(default_factory=list)
    derivedRoles: list[DerivedRoleRef] = Field(default_factory=list)
