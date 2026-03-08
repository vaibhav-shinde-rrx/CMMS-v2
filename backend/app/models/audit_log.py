"""Audit log table. OldValue and NewValue must NEVER contain PasswordHash or other sensitive credentials."""

import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel

from app.models.enums import ActionType, EntityName


# Rule: OldValue and NewValue must never contain PasswordHash or other sensitive
# credentials. When serializing entity state for audit, exclude password_hash,
# password_salt, and any other secrets. Enforced by application code that writes
# audit rows (Phase 3–4).


class AuditLog(SQLModel, table=True):
    """Audit log row. action_type and entity_name stored as string (enum value)."""

    __tablename__ = "audit_log"

    audit_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    action_type: str = Field(max_length=50)  # ActionType enum value
    entity_name: str = Field(max_length=100)  # EntityName enum value
    entity_id: uuid.UUID = Field()
    old_value: Optional[dict[str, Any]] = Field(default=None, sa_type=JSONB)
    new_value: Optional[dict[str, Any]] = Field(default=None, sa_type=JSONB)
    changed_at: datetime = Field(default_factory=datetime.utcnow)
    changed_by: uuid.UUID = Field(foreign_key="users.user_id")
    tenant_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tenants.tenant_id")
