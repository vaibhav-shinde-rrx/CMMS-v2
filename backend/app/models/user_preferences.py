"""User preferences table. Schema is frozen; no API or business logic in this release (FRD §2.3)."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class UserPreferences(SQLModel, table=True):
    """Per-user preferences. One row per user. No API routes in this release."""

    __tablename__ = "user_preferences"

    user_id: uuid.UUID = Field(primary_key=True, foreign_key="users.user_id")
    email_notifications_enabled: bool = Field(default=True)
    sms_notifications_enabled: bool = Field(default=False)
    timezone: str = Field(max_length=100, default="UTC")
    temperature_unit: str = Field(max_length=10, default="C")
    vibration_unit: str = Field(max_length=20, default="mm/s")
    pressure_unit: str = Field(max_length=20, default="bar")
    volume_unit: str = Field(max_length=20, default="L")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
    updated_at: Optional[datetime] = Field(default=None)
    updated_by: Optional[uuid.UUID] = Field(default=None, foreign_key="users.user_id")
