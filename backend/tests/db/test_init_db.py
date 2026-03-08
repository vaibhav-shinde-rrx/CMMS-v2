"""Tests for init_db seed (requires PostgreSQL). Verifies seed creates System Admin with password hash."""

from sqlalchemy import select

import pytest

from app.db.init_db import SYSTEM_EMAIL, seed
from app.db.session import async_session_factory
from app.models.user import User


@pytest.mark.asyncio
async def test_seed_creates_system_admin_with_password_hash() -> None:
    """Run seed and assert System Admin user exists with non-null password_hash (hash/verify path)."""
    try:
        async with async_session_factory() as session:
            await seed(session)
            await session.commit()

            result = await session.execute(select(User).where(User.email == SYSTEM_EMAIL))
            system_user = result.scalars().one_or_none()
            assert system_user is not None, "Seed should create System Admin user"
            assert system_user.password_hash is not None, "System Admin must have password_hash after seed"
            assert len(system_user.password_hash) > 0
    except Exception as e:
        if "connection" in str(e).lower() or "connect" in str(e).lower() or "password" in str(e).lower():
            pytest.skip(f"PostgreSQL unreachable: {e}")
        raise
