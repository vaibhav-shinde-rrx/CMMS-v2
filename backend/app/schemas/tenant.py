"""Tenant request/response schemas. TenantCode not in request; returned in create/detail."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


def _no_angle_braces(v: str) -> str:
    disallow = ("<", ">", "{", "}")
    for c in disallow:
        if c in v:
            raise ValueError(f"Value must not contain {c!r}")
    return v.strip() if isinstance(v, str) else v


class TenantCreate(BaseModel):
    """POST /tenants body. TenantCode is system-generated."""

    tenantName: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    primaryContactName: str = Field(..., min_length=1, max_length=150)
    primaryContactEmail: EmailStr = Field(..., max_length=150)
    primaryContactPhone: str = Field(..., min_length=1, max_length=30)
    secondaryContactName: Optional[str] = Field(None, max_length=150)
    secondaryContactEmail: Optional[EmailStr] = Field(None, max_length=150)
    secondaryContactPhone: Optional[str] = Field(None, max_length=30)

    @field_validator("tenantName")
    @classmethod
    def tenant_name_trim_no_braces(cls, v: str) -> str:
        return _no_angle_braces(v)

    @field_validator("primaryContactName")
    @classmethod
    def primary_contact_name_trim(cls, v: str) -> str:
        return v.strip() if v else v


class TenantUpdate(BaseModel):
    """PUT /tenants/{tenantId} body. updatedAt: value from GET or null if never updated. TenantCode immutable."""

    tenantName: Optional[str] = Field(None, min_length=1, max_length=150)
    description: Optional[str] = None
    primaryContactName: Optional[str] = Field(None, max_length=150)
    primaryContactEmail: Optional[EmailStr] = Field(None, max_length=150)
    primaryContactPhone: Optional[str] = Field(None, max_length=30)
    secondaryContactName: Optional[str] = Field(None, max_length=150)
    secondaryContactEmail: Optional[EmailStr] = Field(None, max_length=150)
    secondaryContactPhone: Optional[str] = Field(None, max_length=30)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")

    @field_validator("tenantName")
    @classmethod
    def tenant_name_trim_no_braces(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return _no_angle_braces(v)


class TenantStatusUpdate(BaseModel):
    """PATCH /tenants/{tenantId}/status body. updatedAt: value from GET or null if never updated."""

    isActive: bool = Field(...)
    updatedAt: Optional[datetime] = Field(None, description="value from GET or null if never updated")


class TenantListItem(BaseModel):
    """One tenant in list response."""

    tenantId: uuid.UUID
    tenantName: str
    tenantCode: str
    description: Optional[str] = None
    primaryContactName: str
    primaryContactEmail: str
    primaryContactPhone: str
    secondaryContactName: Optional[str] = None
    secondaryContactEmail: Optional[str] = None
    secondaryContactPhone: Optional[str] = None
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: Optional[uuid.UUID] = None
    updatedBy: Optional[uuid.UUID] = None


class TenantDetail(BaseModel):
    """Full tenant detail (create response and GET by id)."""

    tenantId: uuid.UUID
    tenantName: str
    tenantCode: str
    description: Optional[str] = None
    primaryContactName: str
    primaryContactEmail: str
    primaryContactPhone: str
    secondaryContactName: Optional[str] = None
    secondaryContactEmail: Optional[str] = None
    secondaryContactPhone: Optional[str] = None
    isActive: bool
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    createdBy: Optional[uuid.UUID] = None
    updatedBy: Optional[uuid.UUID] = None
