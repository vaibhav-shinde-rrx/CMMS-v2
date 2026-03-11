import { createRouter, createRoute, redirect } from '@tanstack/react-router';
import { Route as RootRoute } from './routes/__root';
import { LoginPage } from './pages/LoginPage';
import { PlatformHubPage } from './pages/PlatformHubPage';
import { UserManagementShell } from './components/layout/UserManagementShell';
import { DashboardPage } from './pages/usermanagement/DashboardPage';
import { TenantListPage } from './pages/usermanagement/tenants/TenantListPage';
import { UserListPage } from './pages/usermanagement/users/UserListPage';
import { UserGroupListPage } from './pages/usermanagement/groups/UserGroupListPage';
import { RoleListPage } from './pages/usermanagement/roles/RoleListPage';
import { PermissionsPage } from './pages/usermanagement/permissions/PermissionsPage';
import { AuditLogsPage } from './pages/usermanagement/audit/AuditLogsPage';

const TOKEN_KEY = 'cmms_access_token';

function hasToken(): boolean {
  if (typeof window === 'undefined') return false;
  return !!sessionStorage.getItem(TOKEN_KEY);
}

const rootRoute = RootRoute;

const loginRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/login',
  component: LoginPage,
  beforeLoad: () => {
    if (hasToken()) throw redirect({ to: '/platform' });
  },
});

const platformRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/platform',
  component: PlatformHubPage,
  beforeLoad: () => {
    if (!hasToken()) throw redirect({ to: '/login' });
  },
});

const usermanagementLayoutRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/usermanagement',
  component: UserManagementShell,
  beforeLoad: () => {
    if (!hasToken()) throw redirect({ to: '/login' });
  },
});

const usermanagementIndexRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: '/',
  component: () => {
    throw redirect({ to: '/usermanagement/dashboard' as '/login' });
  },
});

const dashboardRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'dashboard',
  component: DashboardPage,
});

const tenantsRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'tenants',
  component: TenantListPage,
});

const usersRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'users',
  component: UserListPage,
});

const groupsRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'groups',
  component: UserGroupListPage,
});

const rolesRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'roles',
  component: RoleListPage,
});

const permissionsRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'permissions',
  component: PermissionsPage,
});

const auditLogsRoute = createRoute({
  getParentRoute: () => usermanagementLayoutRoute,
  path: 'audit-logs',
  component: AuditLogsPage,
});

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  beforeLoad: () => {
    if (hasToken()) throw redirect({ to: '/platform' });
    throw redirect({ to: '/login' });
  },
  component: () => null,
});

usermanagementLayoutRoute.addChildren([
  usermanagementIndexRoute,
  dashboardRoute,
  tenantsRoute,
  usersRoute,
  groupsRoute,
  rolesRoute,
  permissionsRoute,
  auditLogsRoute,
]);

const routeTree = rootRoute.addChildren([
  indexRoute,
  loginRoute,
  platformRoute,
  usermanagementLayoutRoute,
]);

export const router = createRouter({ routeTree });

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router;
  }
}
