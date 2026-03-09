"""Tenant scope resolution for list endpoints. Per research.md §7."""

import uuid
from typing import Optional

from app.core.dependencies import CurrentUser


def resolve_list_tenant_scope(
    current_user: CurrentUser,
    tenant_id_from_query: Optional[uuid.UUID] = None,
) -> uuid.UUID:
    """
    Resolve effective tenant_id for list endpoints (users, user-groups, roles).

    - Tenant Admin: always JWT tenant_id; query tenantId is ignored.
    - System Admin: use tenant_id_from_query if provided, else JWT tenant_id.
    """
    if current_user.is_system_user and tenant_id_from_query is not None:
        return tenant_id_from_query
    return current_user.tenant_id
