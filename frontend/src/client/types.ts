/**
 * API types aligned with backend 006/007 and contract-updates (updatedAt from GET or null).
 * Backend auth (/users/me) uses snake_case; 007 entities use camelCase.
 */

// --- Auth (006) ---
export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  refresh_token?: string | null;
}

export interface CurrentUserResponse {
  user_id: string;
  email: string;
  first_name: string;
  last_name: string | null;
  tenant_id: string;
  is_system_user: boolean;
  permissions: string[];
}

// --- Pagination ---
export interface PaginatedResponse<T> {
  items: T[];
  totalCount: number;
  pageNumber: number;
  pageSize: number;
  totalPages: number;
}

// --- Structured error ---
export interface ApiErrorBody {
  errorCode: string;
  message: string;
}

// --- Tenants ---
export interface TenantListItem {
  tenantId: string;
  tenantName: string;
  tenantCode: string;
  description: string | null;
  primaryContactName: string;
  primaryContactEmail: string;
  primaryContactPhone: string;
  secondaryContactName?: string | null;
  secondaryContactEmail?: string | null;
  secondaryContactPhone?: string | null;
  isActive: boolean;
  createdAt: string;
  updatedAt: string | null;
  createdBy?: string | null;
  updatedBy?: string | null;
}

export type TenantDetail = TenantListItem;

export interface TenantCreateBody {
  tenantName: string;
  description?: string | null;
  primaryContactName: string;
  primaryContactEmail: string;
  primaryContactPhone: string;
  secondaryContactName?: string | null;
  secondaryContactEmail?: string | null;
  secondaryContactPhone?: string | null;
}

export interface TenantUpdateBody {
  tenantName?: string | null;
  description?: string | null;
  primaryContactName?: string | null;
  primaryContactEmail?: string | null;
  primaryContactPhone?: string | null;
  secondaryContactName?: string | null;
  secondaryContactEmail?: string | null;
  secondaryContactPhone?: string | null;
  updatedAt: string | null;
}

export interface TenantStatusBody {
  isActive: boolean;
  updatedAt: string | null;
}

// --- Users ---
export interface UserListItem {
  userId: string;
  firstName: string;
  lastName: string | null;
  email: string;
  isActive: boolean;
  tenantId: string;
  createdAt: string;
  updatedAt: string | null;
}

export interface GroupRef {
  userGroupId: string;
  groupName: string;
  tenantId: string;
}

export interface DerivedRoleRef {
  roleId: string;
  roleName: string;
  tenantId: string;
}

export interface UserDetail {
  userId: string;
  firstName: string;
  lastName: string | null;
  email: string;
  isActive: boolean;
  tenantId: string;
  createdAt: string;
  updatedAt: string | null;
  groups: GroupRef[];
  derivedRoles: DerivedRoleRef[];
}

export interface UserCreateBody {
  firstName: string;
  lastName?: string | null;
  email: string;
  password: string;
  tenantId: string;
  groupIds: string[];
}

export interface UserUpdateBody {
  firstName?: string | null;
  lastName?: string | null;
  groupIds: string[];
  updatedAt: string | null;
}

export interface UserStatusBody {
  isActive: boolean;
  updatedAt: string | null;
}

// --- User Groups ---
export interface UserGroupListItem {
  userGroupId: string;
  groupName: string;
  description: string | null;
  tenantId: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string | null;
  createdBy?: string;
  updatedBy?: string | null;
}

export interface RoleRef {
  roleId: string;
  roleName: string;
  tenantId: string;
}

export interface UserGroupDetail {
  userGroupId: string;
  groupName: string;
  description: string | null;
  tenantId: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string | null;
  roles: RoleRef[];
  userCount: number;
  createdBy?: string;
  updatedBy?: string | null;
}

export interface UserGroupCreateBody {
  groupName: string;
  description?: string | null;
  roleIds?: string[] | null;
}

export interface UserGroupUpdateBody {
  groupName?: string | null;
  description?: string | null;
  roleIds?: string[] | null;
  updatedAt: string | null;
}

export interface UserGroupStatusBody {
  isActive: boolean;
  updatedAt: string | null;
}

// --- Roles ---
export interface RoleListItem {
  roleId: string;
  roleName: string;
  description: string | null;
  tenantId: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string | null;
  createdBy: string;
  updatedBy: string | null;
}

export interface PermissionRef {
  modulePermissionId: string;
  permissionKey: string;
  moduleName: string;
  permissionName: string;
}

export interface RoleDetail {
  roleId: string;
  roleName: string;
  description: string | null;
  tenantId: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string | null;
  permissions: PermissionRef[];
  groupCount: number;
  createdBy: string;
  updatedBy: string | null;
}

export interface RoleCreateBody {
  roleName: string;
  description?: string | null;
  permissionIds: string[];
}

export interface RoleUpdateBody {
  roleName?: string | null;
  description?: string | null;
  permissionIds: string[];
  updatedAt: string | null;
}

export interface RoleStatusBody {
  isActive: boolean;
  updatedAt: string | null;
}

// --- Permissions ---
export interface PermissionListItem {
  modulePermissionId: string;
  permissionKey: string;
  moduleName: string;
  permissionName: string;
}

// --- Audit logs ---
export interface AuditLogListItem {
  auditId: string;
  entityName: string;
  entityId: string;
  actionType: string;
  oldValue?: Record<string, unknown> | null;
  newValue?: Record<string, unknown> | null;
  changedAt: string;
  changedBy: string;
  tenantId: string | null;
}
