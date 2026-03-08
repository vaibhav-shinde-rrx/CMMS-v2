# Repository classes (one per aggregate or domain)

from app.db.repositories.group_role import GroupRoleRepository
from app.db.repositories.module_permission import ModulePermissionRepository
from app.db.repositories.refresh_token import RefreshTokenRepository
from app.db.repositories.role import RoleRepository
from app.db.repositories.role_module_permission import RoleModulePermissionRepository
from app.db.repositories.tenant import TenantRepository
from app.db.repositories.tenant_user import TenantUserRepository
from app.db.repositories.user import UserRepository
from app.db.repositories.user_group import UserGroupRepository
from app.db.repositories.user_group_user import UserGroupUserRepository

__all__ = [
    "GroupRoleRepository",
    "ModulePermissionRepository",
    "RefreshTokenRepository",
    "RoleRepository",
    "RoleModulePermissionRepository",
    "TenantRepository",
    "TenantUserRepository",
    "UserRepository",
    "UserGroupRepository",
    "UserGroupUserRepository",
]
