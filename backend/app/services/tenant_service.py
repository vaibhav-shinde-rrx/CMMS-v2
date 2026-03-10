"""Tenant service: list, create, get, update, status. Scope and audit per FRD §5.1."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.repositories.tenant import TenantRepository
from app.models.enums import ActionType, EntityName
from app.models.tenant import Tenant
from app.schemas.errors import DependencyDetails
from app.schemas.pagination import PaginatedResponse
from app.schemas.tenant import (
    TenantCreate,
    TenantDetail,
    TenantListItem,
    TenantStatusUpdate,
    TenantUpdate,
)
from app.services.audit_service import log_domain_event
from app.utils.concurrency import updated_at_matches
from app.utils.tenant_code import generate_tenant_code


def _tenant_to_detail(t: Tenant) -> TenantDetail:
    return TenantDetail(
        tenantId=t.tenant_id,
        tenantName=t.tenant_name,
        tenantCode=t.tenant_code,
        description=t.description,
        primaryContactName=t.primary_contact_name,
        primaryContactEmail=t.primary_contact_email,
        primaryContactPhone=t.primary_contact_phone,
        secondaryContactName=t.secondary_contact_name,
        secondaryContactEmail=t.secondary_contact_email,
        secondaryContactPhone=t.secondary_contact_phone,
        isActive=t.is_active,
        createdAt=t.created_at,
        updatedAt=t.updated_at,
        createdBy=t.created_by,
        updatedBy=t.updated_by,
    )


def _tenant_to_list_item(t: Tenant) -> TenantListItem:
    return TenantListItem(
        tenantId=t.tenant_id,
        tenantName=t.tenant_name,
        tenantCode=t.tenant_code,
        description=t.description,
        primaryContactName=t.primary_contact_name,
        primaryContactEmail=t.primary_contact_email,
        primaryContactPhone=t.primary_contact_phone,
        secondaryContactName=t.secondary_contact_name,
        secondaryContactEmail=t.secondary_contact_email,
        secondaryContactPhone=t.secondary_contact_phone,
        isActive=t.is_active,
        createdAt=t.created_at,
        updatedAt=t.updated_at,
        createdBy=t.created_by,
        updatedBy=t.updated_by,
    )


def _tenant_snapshot(t: Tenant) -> dict:
    """Snapshot for audit; no sensitive fields (tenants have none)."""
    return {
        "tenant_id": str(t.tenant_id),
        "tenant_name": t.tenant_name,
        "tenant_code": t.tenant_code,
        "is_active": t.is_active,
    }


async def list_tenants(
    session: AsyncSession,
    current_user: CurrentUser,
    page_number: int,
    page_size: int,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> PaginatedResponse[TenantListItem]:
    """List tenants. Tenant Admin sees only JWT tenant; System Admin sees all. Omit is_active = active only."""
    repo = TenantRepository(session)
    tenant_id_scope = None if current_user.is_system_user else current_user.tenant_id
    effective_active = is_active if is_active is not None else True
    items, total_count = await repo.list_(
        tenant_id_scope=tenant_id_scope,
        is_active=effective_active,
        search=search,
        page_number=page_number,
        page_size=page_size,
    )
    total_pages = (total_count + page_size - 1) // page_size if page_size else 0
    return PaginatedResponse(
        items=[_tenant_to_list_item(t) for t in items],
        totalCount=total_count,
        pageNumber=page_number,
        pageSize=page_size,
        totalPages=total_pages,
    )


async def create_tenant(
    session: AsyncSession,
    current_user: CurrentUser,
    body: TenantCreate,
) -> TenantDetail:
    """Create tenant. TenantCode system-generated; duplicate name (case-insensitive) -> 409."""
    repo = TenantRepository(session)
    if await repo.get_by_name_insensitive(body.tenantName) is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "errorCode": "TENANT_DUPLICATE_NAME",
                "message": "Tenant name already exists.",
            },
        )
    for _ in range(5):
        code = generate_tenant_code()
        if await repo.get_by_tenant_code(code) is None:
            break
    else:
        raise HTTPException(
            status_code=500,
            detail={"errorCode": "TENANT_CODE_GENERATION", "message": "Could not generate unique tenant code."},
        )
    tenant = Tenant(
        tenant_name=body.tenantName.strip(),
        tenant_code=code,
        description=body.description,
        subscription_plan="Basic",
        timezone="UTC",
        primary_contact_name=body.primaryContactName.strip(),
        primary_contact_email=body.primaryContactEmail,
        primary_contact_phone=body.primaryContactPhone.strip(),
        secondary_contact_name=body.secondaryContactName.strip() if body.secondaryContactName else None,
        secondary_contact_email=body.secondaryContactEmail,
        secondary_contact_phone=body.secondaryContactPhone.strip() if body.secondaryContactPhone else None,
        is_active=True,
        created_by=current_user.user_id,
    )
    tenant = await repo.create(tenant)
    await log_domain_event(
        session,
        EntityName.TENANT,
        ActionType.TENANT_CREATE,
        tenant.tenant_id,
        current_user.user_id,
        new_value=_tenant_snapshot(tenant),
    )
    return _tenant_to_detail(tenant)


async def get_tenant_by_id(
    session: AsyncSession,
    current_user: CurrentUser,
    tenant_id: uuid.UUID,
) -> TenantDetail:
    """Get tenant by id. 404 if not found or out-of-scope (Tenant Admin and different tenant)."""
    repo = TenantRepository(session)
    tenant = await repo.get_by_id(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    if not current_user.is_system_user and tenant.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    return _tenant_to_detail(tenant)


async def update_tenant(
    session: AsyncSession,
    current_user: CurrentUser,
    tenant_id: uuid.UUID,
    body: TenantUpdate,
) -> TenantDetail:
    """Update tenant. 409 on updatedAt mismatch or duplicate name. TenantCode immutable."""
    repo = TenantRepository(session)
    tenant = await repo.get_by_id(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    if not current_user.is_system_user and tenant.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    if not updated_at_matches(tenant.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "TENANT_CONCURRENCY", "message": "Tenant was updated by another user."},
        )
    if body.tenantName is not None and await repo.get_by_name_insensitive(body.tenantName, exclude_tenant_id=tenant_id):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "TENANT_DUPLICATE_NAME", "message": "Tenant name already exists."},
        )
    old_snapshot = _tenant_snapshot(tenant)
    if body.tenantName is not None:
        tenant.tenant_name = body.tenantName.strip()
    if body.description is not None:
        tenant.description = body.description
    if body.primaryContactName is not None:
        tenant.primary_contact_name = body.primaryContactName.strip()
    if body.primaryContactEmail is not None:
        tenant.primary_contact_email = body.primaryContactEmail
    if body.primaryContactPhone is not None:
        tenant.primary_contact_phone = body.primaryContactPhone.strip()
    if body.secondaryContactName is not None:
        tenant.secondary_contact_name = body.secondaryContactName.strip() or None
    if body.secondaryContactEmail is not None:
        tenant.secondary_contact_email = body.secondaryContactEmail
    if body.secondaryContactPhone is not None:
        tenant.secondary_contact_phone = body.secondaryContactPhone.strip() or None
    now = datetime.utcnow()
    tenant.updated_at = now
    tenant.updated_by = current_user.user_id
    await repo.update(tenant)
    await log_domain_event(
        session,
        EntityName.TENANT,
        ActionType.TENANT_UPDATE,
        tenant.tenant_id,
        current_user.user_id,
        tenant_id=tenant.tenant_id,
        old_value=old_snapshot,
        new_value=_tenant_snapshot(tenant),
    )
    return _tenant_to_detail(tenant)


async def set_tenant_status(
    session: AsyncSession,
    current_user: CurrentUser,
    tenant_id: uuid.UUID,
    body: TenantStatusUpdate,
) -> TenantDetail:
    """Activate or deactivate tenant. 400 with details if deactivation blocked by dependencies."""
    repo = TenantRepository(session)
    tenant = await repo.get_by_id(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    if not current_user.is_system_user and tenant.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail={"errorCode": "TENANT_NOT_FOUND", "message": "Tenant not found."})
    if not updated_at_matches(tenant.updated_at, body.updatedAt):
        raise HTTPException(
            status_code=409,
            detail={"errorCode": "TENANT_CONCURRENCY", "message": "Tenant was updated by another user."},
        )
    if not body.isActive:
        active_users = await repo.count_active_users(tenant_id)
        active_groups = await repo.count_active_user_groups(tenant_id)
        active_roles = await repo.count_active_roles(tenant_id)
        if active_users > 0 or active_groups > 0 or active_roles > 0:
            raise HTTPException(
                status_code=400,
                detail={
                    "errorCode": "TENANT_DEACTIVATE_DEPENDENCIES",
                    "message": "Cannot deactivate tenant while it has active users, groups, or roles.",
                    "details": DependencyDetails(
                        activeUserCount=active_users,
                        activeGroupCount=active_groups,
                        activeRoleCount=active_roles,
                    ).model_dump(exclude_none=True),
                },
            )
    old_snapshot = _tenant_snapshot(tenant)
    tenant.is_active = body.isActive
    now = datetime.utcnow()
    tenant.updated_at = now
    tenant.updated_by = current_user.user_id
    await repo.update(tenant)
    action = ActionType.TENANT_ACTIVATE if body.isActive else ActionType.TENANT_DEACTIVATE
    await log_domain_event(
        session,
        EntityName.TENANT,
        action,
        tenant.tenant_id,
        current_user.user_id,
        tenant_id=tenant.tenant_id,
        old_value=old_snapshot,
        new_value=_tenant_snapshot(tenant),
    )
    return _tenant_to_detail(tenant)
