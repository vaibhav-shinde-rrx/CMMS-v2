"""Refresh token table. token_hash stores SHA-256 hash only; must never contain the plaintext token."""

import uuid
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class RefreshToken(SQLModel, table=True):
    """Refresh token row. token_hash is a SHA-256 hash; never store the plaintext token."""

    __tablename__ = "refresh_tokens"

    refresh_token_id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    user_id: uuid.UUID = Field(foreign_key="users.user_id")
    token_hash: str = Field(max_length=255)
    expires_at: datetime = Field()
    is_revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    revoked_at: Optional[datetime] = Field(default=None)
