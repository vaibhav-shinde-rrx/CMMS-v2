"""Refresh token repository: create, get by hash, revoke, revoke all for user."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    """Refresh token persistence. Accept AsyncSession as dependency."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        token_hash: str,
        user_id: uuid.UUID,
        expires_at: datetime,
    ) -> RefreshToken:
        """Insert a new refresh token row. Caller must hash the token (e.g. SHA-256) before passing."""
        row = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def get_by_token_hash(self, token_hash: str) -> RefreshToken | None:
        """Find a refresh token by its hash. Returns None if not found."""
        result = await self.session.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
        return result.scalars().one_or_none()

    async def revoke(self, refresh_token: RefreshToken) -> None:
        """Mark token as revoked (IsRevoked=True, RevokedAt=now)."""
        refresh_token.is_revoked = True
        refresh_token.revoked_at = datetime.now(timezone.utc)
        self.session.add(refresh_token)
        await self.session.flush()

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> int:
        """Revoke all refresh tokens for the given user. Returns count of rows updated."""
        result = await self.session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked.is_(False),
            )
            .values(
                is_revoked=True,
                revoked_at=datetime.now(timezone.utc),
            )
        )
        return result.rowcount or 0
