"""User model per LDM. password_hash and password_salt nullable for Okta-only users."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    """User table. Partial unique index on okta_user_id (WHERE NOT NULL) in migration."""

    __tablename__ = "users"

    user_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    okta_user_id: Optional[str] = Field(default=None, max_length=150)
    auth_provider: str = Field(default="LOCAL", max_length=50)
    email: str = Field(max_length=255, unique=True, index=True)
    password_hash: Optional[str] = Field(default=None, max_length=255)
    password_salt: Optional[str] = Field(default=None, max_length=255)
    first_name: str = Field(max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    job_title: Optional[str] = Field(default=None, max_length=150)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    street_address: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    country: Optional[str] = Field(default=None, max_length=100)
    postal_code: Optional[str] = Field(default=None, max_length=20)
    is_email_verified: bool = Field(default=False)
    failed_login_attempts: int = Field(default=0)
    is_locked: bool = Field(default=False)
    lockout_until: Optional[datetime] = Field(default=None)
    is_active: bool = Field(default=True)
    is_system_user: bool = Field(default=False)
    last_login_at: Optional[datetime] = Field(default=None)
    password_updated_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
