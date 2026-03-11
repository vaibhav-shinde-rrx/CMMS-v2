import { useEffect, useState } from 'react';
import { Link, Outlet, useNavigate, useLocation } from '@tanstack/react-router';
import { useAuth } from '@/contexts/AuthContext';
import { TenantScopeProvider, useTenantScope } from '@/contexts/TenantScopeContext';
import { canAccessUserManagement } from '@/utils/role-label';
import { listTenants } from '@/client/tenants';
import type { TenantListItem } from '@/client/types';
import {
  LayoutDashboard,
  Building2,
  Users,
  UsersRound,
  ShieldCheck,
  KeyRound,
  FileText,
  Bell,
  ChevronDown,
  LogOut,
  ArrowLeft,
  ChevronRight,
} from 'lucide-react';

const NAV: Array<{
  to: string;
  label: string;
  permission?: string;
  systemAdminOnly?: boolean;
  icon: typeof LayoutDashboard;
}> = [
  { to: '/usermanagement/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/usermanagement/tenants', label: 'Tenants', permission: 'TENANT_VIEW', icon: Building2 },
  { to: '/usermanagement/users', label: 'Users', permission: 'USER_VIEW', icon: Users },
  { to: '/usermanagement/groups', label: 'User Groups', permission: 'GROUP_VIEW', icon: UsersRound },
  { to: '/usermanagement/roles', label: 'Roles', permission: 'ROLE_VIEW', icon: ShieldCheck },
  { to: '/usermanagement/permissions', label: 'Permissions', systemAdminOnly: true, icon: KeyRound },
  { to: '/usermanagement/audit-logs', label: 'Audit Logs', permission: 'TENANT_VIEW', icon: FileText },
];

const ROUTE_LABELS: Record<string, string> = {
  '/usermanagement/dashboard': 'Dashboard',
  '/usermanagement/tenants': 'Tenants',
  '/usermanagement/users': 'Users',
  '/usermanagement/groups': 'User Groups',
  '/usermanagement/roles': 'Roles',
  '/usermanagement/permissions': 'Permissions',
  '/usermanagement/audit-logs': 'Audit Logs',
};

function buildBreadcrumbs(pathname: string): { label: string; path?: string }[] {
  const base = { label: 'User Management', path: '/usermanagement/dashboard' as const };
  const path = pathname.replace(/^\/usermanagement\/?/, '') || 'dashboard';
  const pageLabel = ROUTE_LABELS[`/usermanagement/${path}`] ?? path;
  if (path === 'dashboard') return [base];
  return [base, { label: pageLabel }];
}

function UserManagementShellInner() {
  const { user, isLoading, logout, roleLabel } = useAuth();
  const { selectedTenantId, setSelectedTenantId } = useTenantScope();
  const navigate = useNavigate();
  const location = useLocation();
  const canAccess = canAccessUserManagement(user ?? null);
  const isSystemAdmin = user?.is_system_user ?? false;
  const [tenants, setTenants] = useState<TenantListItem[]>([]);
  const [tenantLoadError, setTenantLoadError] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [tenantDropdownOpen, setTenantDropdownOpen] = useState(false);

  useEffect(() => {
    if (!isLoading && !canAccess) {
      navigate({ to: '/platform' });
    }
  }, [isLoading, canAccess, navigate]);

  useEffect(() => {
    if (!canAccess || !isSystemAdmin) return;
    listTenants({ pageNumber: 1, pageSize: 100 })
      .then(({ data }) => {
        if (data?.items) setTenants(data.items);
        setTenantLoadError(false);
      })
      .catch(() => setTenantLoadError(true));
  }, [canAccess, isSystemAdmin]);

  const handleLogout = () => {
    setUserMenuOpen(false);
    logout().then(() => navigate({ to: '/login' }));
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface">
        <p className="text-muted">Loading…</p>
      </div>
    );
  }
  if (!canAccess) {
    return null;
  }

  const visibleNav = NAV.filter((item) => {
    if (item.systemAdminOnly) return isSystemAdmin;
    if (item.permission) return user?.permissions?.includes(item.permission);
    return true;
  });

  const breadcrumbs = buildBreadcrumbs(location.pathname);
  const selectedTenant = tenants.find((t) => t.tenantId === selectedTenantId);
  const displayTenantName = selectedTenant?.tenantName ?? 'All tenants';

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-surface">
      {/* Topbar: navy, logo + bell + avatar */}
      <header
        className="flex items-center shrink-0 z-40"
        style={{
          height: 64,
          backgroundColor: '#0d1f3c',
          borderBottom: '1px solid rgba(255,255,255,0.08)',
        }}
      >
        <div className="flex items-center gap-3 pl-4">
          <Link to="/platform" className="flex items-center gap-2 shrink-0">
            <img
              src="/perceptiv.svg"
              alt="Logo"
              className="h-8 w-8 object-contain"
            />
          </Link>
          <span
            className="text-white/40 uppercase tracking-widest"
            style={{ fontSize: 9, letterSpacing: '0.12em' }}
          >
            User Management
          </span>
        </div>
        <div className="flex-1" />
        <div className="flex items-center gap-2 pr-4 shrink-0">
          <button
            type="button"
            className="relative p-1.5 text-white/60 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
            aria-label="Notifications"
          >
            <Bell size={16} />
          </button>
          <div className="relative">
            <button
              type="button"
              onClick={() => {
                setUserMenuOpen((o) => !o);
                setTenantDropdownOpen(false);
              }}
              className="flex items-center gap-2 px-2 py-1.5 hover:bg-white/10 rounded-lg transition-colors"
            >
              <div
                className="w-7 h-7 rounded-full bg-[#22c55e] flex items-center justify-center text-white font-semibold shrink-0"
                style={{ fontSize: 12 }}
              >
                {user?.first_name?.[0] ?? user?.email?.[0] ?? '?'}
              </div>
              <div className="hidden md:flex flex-col items-start leading-none gap-0.5">
                <span className="text-white font-medium" style={{ fontSize: 12 }}>
                  {(([user?.first_name, user?.last_name].filter(Boolean).join(' ') || user?.email) ?? 'Guest')}
                </span>
                <span className="text-white/50" style={{ fontSize: 10 }}>
                  {user?.email ?? ''}
                </span>
              </div>
              <ChevronDown size={12} className="text-white/50" />
            </button>
            {userMenuOpen && (
              <>
                <div
                  className="fixed inset-0 z-40"
                  aria-hidden
                  onClick={() => setUserMenuOpen(false)}
                />
                <div className="absolute top-full right-0 mt-1 w-52 bg-white rounded-xl shadow-xl border border-gray-100 z-50 py-1.5 overflow-hidden">
                  <div className="px-4 py-3 border-b border-gray-100">
                    <p className="font-semibold text-gray-900" style={{ fontSize: 13 }}>
                      {(([user?.first_name, user?.last_name].filter(Boolean).join(' ') || user?.email) ?? 'Guest')}
                    </p>
                    <p className="text-gray-400 mt-0.5" style={{ fontSize: 12 }}>
                      {user?.email ?? ''}
                    </p>
                    <span
                      className="inline-block mt-1.5 bg-[#22c55e]/10 text-[#22c55e] px-2 py-0.5 rounded-full font-semibold"
                      style={{ fontSize: 10 }}
                    >
                      {roleLabel ?? 'User'}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="flex items-center gap-2 w-full px-4 py-2.5 text-red-600 hover:bg-red-50 transition-colors"
                    style={{ fontSize: 13 }}
                  >
                    <LogOut size={14} />
                    Sign Out
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar: navy, nav + Back to Platform */}
        <aside
          className="flex flex-col text-white shrink-0 overflow-hidden w-56"
          style={{
            backgroundColor: '#0d1f3c',
            borderRight: '1px solid rgba(255,255,255,0.08)',
          }}
        >
          <nav className="flex-1 py-2 overflow-y-auto overflow-x-hidden">
            {visibleNav.map(({ to, label, icon: Icon }) => {
              const isActive =
                to === '/usermanagement/dashboard'
                  ? location.pathname === '/usermanagement/dashboard' || location.pathname === '/usermanagement'
                  : location.pathname.startsWith(to);
              return (
                <Link
                  key={to}
                  to={to}
                  className={`flex items-center py-2.5 px-5 gap-3 text-sm transition-colors whitespace-nowrap ${
                    isActive
                      ? 'bg-[#22c55e]/10 text-[#22c55e] border-r-2 border-[#22c55e]'
                      : 'text-white/65 hover:text-white hover:bg-white/5'
                  }`}
                >
                  <Icon
                    size={16}
                    className={`shrink-0 ${isActive ? 'text-[#22c55e]' : 'text-white/50'}`}
                  />
                  <span style={{ fontSize: 13, fontWeight: isActive ? 500 : 400 }}>{label}</span>
                </Link>
              );
            })}
          </nav>
          <div
            className="px-5 py-3 border-t border-white/10"
            style={{ borderTop: '1px solid rgba(255,255,255,0.08)' }}
          >
            <Link
              to="/platform"
              className="flex items-center gap-1.5 text-white/40 hover:text-white/70 transition-colors"
              style={{ fontSize: 11 }}
            >
              <ArrowLeft size={11} />
              Back to Platform
            </Link>
          </div>
        </aside>

        {/* Main: subheader + content */}
        <main
          className="flex-1 overflow-y-auto flex flex-col bg-surface min-w-0"
          onClick={() => {
            setUserMenuOpen(false);
            setTenantDropdownOpen(false);
          }}
        >
          {/* Subheader: breadcrumbs + tenant selector */}
          <div
            className="shrink-0 flex items-center justify-between gap-4 px-6 py-2 bg-white"
            style={{
              borderBottom: '1px solid #e8ecf0',
              minHeight: 60,
            }}
          >
            <div className="flex items-center gap-1.5">
              {breadcrumbs.map((crumb, i) => {
                const isLast = i === breadcrumbs.length - 1;
                return (
                  <div key={i} className="flex items-center gap-1.5">
                    {i > 0 && <ChevronRight size={12} className="text-gray-300 shrink-0" />}
                    {crumb.path && !isLast ? (
                      <Link
                        to={crumb.path}
                        className="text-[#22c55e] hover:text-[#16a34a] transition-colors"
                        style={{ fontSize: 13, fontWeight: 500 }}
                      >
                        {crumb.label}
                      </Link>
                    ) : (
                      <span
                        className={isLast ? 'text-gray-600' : 'text-gray-400'}
                        style={{ fontSize: 13, fontWeight: isLast ? 500 : 400 }}
                      >
                        {crumb.label}
                      </span>
                    )}
                  </div>
                );
              })}
            </div>
            <div className="flex items-center gap-2.5 shrink-0">
              {isSystemAdmin ? (
                <div className="relative">
                  <button
                    type="button"
                    onClick={() => {
                      setTenantDropdownOpen((o) => !o);
                      setUserMenuOpen(false);
                    }}
                    className="flex items-center gap-1.5 border border-gray-200 rounded-lg px-3 py-1.5 bg-white hover:border-gray-300 hover:bg-gray-50 transition-colors"
                    style={{ fontSize: 13 }}
                  >
                    <Building2 size={13} className="text-gray-400 shrink-0" />
                    <span className="text-gray-700 whitespace-nowrap">
                      {tenantLoadError ? 'Failed to load' : tenants.length === 0 ? 'Loading…' : displayTenantName}
                    </span>
                    <ChevronDown size={12} className="text-gray-400 ml-0.5" />
                  </button>
                  {tenantDropdownOpen && !tenantLoadError && (
                    <>
                      <div
                        className="fixed inset-0 z-40"
                        aria-hidden
                        onClick={() => setTenantDropdownOpen(false)}
                      />
                      <div className="absolute top-full right-0 mt-1.5 w-52 bg-white rounded-xl shadow-xl border border-gray-100 z-50 py-1.5 overflow-hidden">
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedTenantId(null);
                            setTenantDropdownOpen(false);
                          }}
                          className={`w-full text-left px-4 py-2 transition-colors flex items-center justify-between ${
                            !selectedTenantId ? 'bg-[#22c55e]/8 text-[#22c55e]' : 'text-gray-700 hover:bg-gray-50'
                          }`}
                          style={{ fontSize: 13 }}
                        >
                          <span>All tenants</span>
                          {!selectedTenantId && (
                            <span className="w-1.5 h-1.5 rounded-full bg-[#22c55e]" />
                          )}
                        </button>
                        {tenants.map((t) => (
                          <button
                            key={t.tenantId}
                            type="button"
                            onClick={() => {
                              setSelectedTenantId(t.tenantId);
                              setTenantDropdownOpen(false);
                            }}
                            className={`w-full text-left px-4 py-2 transition-colors flex items-center justify-between ${
                              selectedTenantId === t.tenantId ? 'bg-[#22c55e]/8 text-[#22c55e]' : 'text-gray-700 hover:bg-gray-50'
                            }`}
                            style={{ fontSize: 13 }}
                          >
                            <span>{t.tenantName}</span>
                            {selectedTenantId === t.tenantId && (
                              <span className="w-1.5 h-1.5 rounded-full bg-[#22c55e]" />
                            )}
                          </button>
                        ))}
                      </div>
                    </>
                  )}
                </div>
              ) : (
                <div
                  className="flex items-center gap-1.5 border border-gray-100 rounded-lg px-3 py-1.5 bg-gray-50"
                  style={{ fontSize: 13 }}
                >
                  <Building2 size={13} className="text-gray-400 shrink-0" />
                  <span className="text-gray-600 whitespace-nowrap">Your tenant</span>
                </div>
              )}
            </div>
          </div>
          <div className="flex-1 p-6">
            <Outlet />
          </div>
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
