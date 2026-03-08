"""Tenant model per LDM. Case-insensitive uniqueness on name/code enforced in migrations."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Tenant(SQLModel, table=True):
    """Tenant table. created_by/updated_by FK to users (nullable)."""

    __tablename__ = "tenants"

    tenant_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    tenant_name: str = Field(max_length=150, index=False)
    tenant_code: str = Field(max_length=50, index=False)
    description: Optional[str] = Field(default=None, max_length=2**31 - 1)
    subscription_plan: Optional[str] = Field(default="Basic", max_length=50)
    timezone: Optional[str] = Field(default="UTC", max_length=100)
    primary_contact_name: str = Field(max_length=150)
    primary_contact_email: str = Field(max_length=150)
    primary_contact_phone: str = Field(max_length=30)
    secondary_contact_name: Optional[str] = Field(default=None, max_length=150)
    secondary_contact_email: Optional[str] = Field(default=None, max_length=150)
    secondary_contact_phone: Optional[str] = Field(default=None, max_length=30)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
