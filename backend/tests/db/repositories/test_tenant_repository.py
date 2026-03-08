"""Async test for TenantRepository using get_session and real DB (requires running PostgreSQL)."""

import uuid

import pytest

from app.db.repositories.tenant import TenantRepository
from app.db.session import async_session_factory
from app.models.tenant import Tenant


@pytest.mark.asyncio
async def test_tenant_repository_create_and_get_by_id() -> None:
    """TenantRepository create and get_by_id round-trip (integration; needs DB). Skips if DB unreachable."""
    try:
        async with async_session_factory() as session:
            repo = TenantRepository(session)
            tenant = Tenant(
                tenant_name="Test Tenant",
                tenant_code=f"TEST_{uuid.uuid4().hex[:8]}",
                primary_contact_name="Test",
                primary_contact_email="test@test.local",
                primary_contact_phone="",
            )
            created = await repo.create(tenant)
            await session.commit()
            assert created.tenant_id is not None

            loaded = await repo.get_by_id(created.tenant_id)
            assert loaded is not None
            assert loaded.tenant_id == created.tenant_id
            assert loaded.tenant_code == created.tenant_code
            assert loaded.tenant_name == "Test Tenant"

            await repo.delete(loaded)
            await session.commit()

            gone = await repo.get_by_id(created.tenant_id)
            assert gone is None
    except Exception as e:
        if "connection" in str(e).lower() or "connect" in str(e).lower() or "password" in str(e).lower():
            pytest.skip(f"PostgreSQL unreachable: {e}")
        raise
