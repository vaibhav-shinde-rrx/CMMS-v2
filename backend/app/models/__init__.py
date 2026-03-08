"""SQLModel table models and audit enums. Re-export for Alembic and app. Metadata is shared across all table models."""

from sqlmodel import SQLModel

from app.models.enums import ActionType, EntityName
from app.models.user import User  # No FK to Tenant; must load before Tenant
from app.models.tenant import Tenant
from app.models.user_group import UserGroup
from app.models.role import Role
from app.models.module_permission import ModulePermission
from app.models.tenant_user import TenantUser
from app.models.user_group_user import UserGroupUser
from app.models.group_role import GroupRole
from app.models.role_module_permission import RoleModulePermission
from app.models.audit_log import AuditLog
from app.models.refresh_token import RefreshToken
from app.models.user_preferences import UserPreferences

__all__ = [
    "ActionType",
    "EntityName",
    "AuditLog",
    "GroupRole",
    "RefreshToken",
    "ModulePermission",
    "Role",
    "RoleModulePermission",
    "Tenant",
    "TenantUser",
    "User",
    "UserGroup",
    "UserGroupUser",
    "UserPreferences",
]

# Alembic imports target_metadata from here
metadata = SQLModel.metadata
