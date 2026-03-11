import { useEffect, useState } from 'react';
import { Link, Outlet, useNavigate } from '@tanstack/react-router';
import { useAuth } from '@/contexts/AuthContext';
import { TenantScopeProvider, useTenantScope } from '@/contexts/TenantScopeContext';
import { canAccessUserManagement } from '@/utils/role-label';
import { listTenants } from '@/client/tenants';
import type { TenantListItem } from '@/client/types';

const NAV: Array<{
  to: string;
  label: string;
  permission?: string;
  systemAdminOnly?: boolean;
}> = [
  { to: '/usermanagement/dashboard', label: 'Dashboard' },
  { to: '/usermanagement/tenants', label: 'Tenants', permission: 'TENANT_VIEW' },
  { to: '/usermanagement/users', label: 'Users', permission: 'USER_VIEW' },
  { to: '/usermanagement/groups', label: 'User Groups', permission: 'GROUP_VIEW' },
  { to: '/usermanagement/roles', label: 'Roles', permission: 'ROLE_VIEW' },
  { to: '/usermanagement/permissions', label: 'Permissions', systemAdminOnly: true },
  { to: '/usermanagement/audit-logs', label: 'Audit Logs', permission: 'TENANT_VIEW' },
];

function UserManagementShellInner() {
  const { user, isLoading, logout, roleLabel } = useAuth();
  const { selectedTenantId, setSelectedTenantId } = useTenantScope();
  const navigate = useNavigate();
  const canAccess = canAccessUserManagement(user ?? null);
  const isSystemAdmin = user?.is_system_user ?? false;
  const [tenants, setTenants] = useState<TenantListItem[]>([]);

  useEffect(() => {
    if (!isLoading && !canAccess) {
      navigate({ to: '/platform' });
    }
  }, [isLoading, canAccess, navigate]);

  useEffect(() => {
    if (!canAccess || !isSystemAdmin) return;
    listTenants({ pageNumber: 1, pageSize: 100 }).then(({ data }) => {
      if (data?.items) setTenants(data.items);
    });
  }, [canAccess, isSystemAdmin]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-muted">Loading…</p>
      </div>
    );
  }
  if (!canAccess) {
    return null;
  }

  const visibleNav = NAV.filter((item) => {
    if (item.systemAdminOnly) return isSystemAdmin;
    if (item.permission) return user?.permissions.includes(item.permission);
    return true;
  });

  return (
    <div className="min-h-screen flex bg-surface">
      <aside className="w-56 flex-shrink-0 bg-primary text-white">
        <div className="p-4">
          <Link to="/platform" className="text-sm text-white/90 hover:text-white">
            ← Back to Platform
          </Link>
        </div>
        <nav className="mt-4 px-2 space-y-1">
          {visibleNav.map(({ to, label }) => (
            <Link
              key={to}
              to={to}
              className="block px-3 py-2 rounded text-sm text-white/90 hover:bg-primary-light hover:text-white"
              activeProps={{ className: 'bg-primary-light text-white' }}
            >
              {label}
            </Link>
          ))}
        </nav>
      </aside>
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 flex-shrink-0 border-b border-border bg-white flex items-center justify-between px-6">
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted">User Management</span>
            {isSystemAdmin && tenants.length > 0 && (
              <select
                value={selectedTenantId ?? ''}
                onChange={(e) => setSelectedTenantId(e.target.value || null)}
                className="text-sm border border-border rounded px-2 py-1 text-foreground bg-white"
              >
                <option value="">All tenants</option>
                {tenants.map((t) => (
                  <option key={t.tenantId} value={t.tenantId}>
                    {t.tenantName}
                  </option>
                ))}
              </select>
            )}
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-foreground">
              {user?.first_name} {user?.last_name} ({user?.email}) · {roleLabel}
            </span>
            <button
              type="button"
              onClick={() => logout().then(() => navigate({ to: '/login' }))}
              className="text-sm text-accent hover:underline"
            >
              Sign Out
            </button>
          </div>
        </header>
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export function UserManagementShell() {
  return (
    <TenantScopeProvider>
      <UserManagementShellInner />
    </TenantScopeProvider>
  );
}
