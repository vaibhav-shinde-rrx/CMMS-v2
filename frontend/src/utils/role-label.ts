import type { CurrentUserResponse } from '@/client/types';

/**
 * Derive display role label from current user (is_system_user + permissions).
 */
export function getRoleLabel(user: CurrentUserResponse | null): string {
  if (!user) return 'User';
  if (user.is_system_user) return 'System Admin';
  // Tenant Admin: has TENANT_VIEW and typically other admin perms; Standard User has limited perms
  const hasTenantView = user.permissions.includes('TENANT_VIEW');
  const hasUserView = user.permissions.includes('USER_VIEW');
  const hasGroupView = user.permissions.includes('GROUP_VIEW');
  const hasRoleView = user.permissions.includes('ROLE_VIEW');
  if (hasTenantView || hasUserView || hasGroupView || hasRoleView) return 'Tenant Admin';
  return 'User';
}

/** True if user can access User Management module (System Admin or Tenant Admin). */
export function canAccessUserManagement(user: CurrentUserResponse | null): boolean {
  if (!user) return false;
  if (user.is_system_user) return true;
  return getRoleLabel(user) === 'Tenant Admin';
}
