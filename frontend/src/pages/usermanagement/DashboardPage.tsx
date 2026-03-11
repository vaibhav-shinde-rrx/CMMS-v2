import { useQuery } from '@tanstack/react-query';
import {
  Building2,
  Users,
  UsersRound,
  ShieldCheck,
  Activity,
  CheckCircle2,
  Clock,
  ArrowRight,
} from 'lucide-react';
import { useNavigate } from '@tanstack/react-router';
import { useAuth } from '@/contexts/AuthContext';
import { useTenantScope } from '@/contexts/TenantScopeContext';
import { listTenants } from '@/client/tenants';
import { listUsers } from '@/client/users';
import { listUserGroups } from '@/client/user-groups';
import { listRoles } from '@/client/roles';
import { listAuditLogs } from '@/client/audit-logs';

function timeAgo(dateStr: string): string {
  const now = new Date();
  const then = new Date(dateStr);
  const diffMs = now.getTime() - then.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 60) return `${diffMins} min ago`;
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)} hours ago`;
  return `${Math.floor(diffMins / 1440)} days ago`;
}

const ACTION_COLORS: Record<string, string> = {
  USER_CREATED: 'bg-emerald-100 text-emerald-700',
  USER_STATUS_CHANGED: 'bg-amber-100 text-amber-700',
  GROUP_UPDATED: 'bg-blue-100 text-blue-700',
  GROUP_STATUS_CHANGED: 'bg-amber-100 text-amber-700',
  TENANT_CREATED: 'bg-purple-100 text-purple-700',
  TENANT_UPDATED: 'bg-blue-100 text-blue-700',
  ROLE_CREATED: 'bg-emerald-100 text-emerald-700',
  ROLE_UPDATED: 'bg-blue-100 text-blue-700',
};

export function DashboardPage() {
  const { user } = useAuth();
  const { selectedTenantId } = useTenantScope();
  const navigate = useNavigate();

  const name = user ? [user.first_name, user.last_name].filter(Boolean).join(' ') || user.email : '';

  const tenantsQuery = useQuery({
    queryKey: ['tenants', 1, 100, undefined],
    queryFn: () => listTenants({ pageNumber: 1, pageSize: 100 }),
  });
  const usersQuery = useQuery({
    queryKey: ['users', 1, 100, undefined, undefined, selectedTenantId ?? undefined],
    queryFn: () => listUsers({ pageNumber: 1, pageSize: 100, tenantId: selectedTenantId ?? undefined }),
  });
  const groupsQuery = useQuery({
    queryKey: ['user-groups', 1, 100, undefined, undefined, selectedTenantId ?? undefined],
    queryFn: () => listUserGroups({ pageNumber: 1, pageSize: 100, tenantId: selectedTenantId ?? undefined }),
  });
  const rolesQuery = useQuery({
    queryKey: ['roles', 1, 100, undefined, undefined, selectedTenantId ?? undefined],
    queryFn: () => listRoles({ pageNumber: 1, pageSize: 100, tenantId: selectedTenantId ?? undefined }),
  });
  const auditQuery = useQuery({
    queryKey: ['audit-logs', 1, 5, selectedTenantId ?? undefined],
    queryFn: () => listAuditLogs({ pageNumber: 1, pageSize: 5, tenantId: selectedTenantId ?? undefined }),
  });

  const tenants = tenantsQuery.data?.data?.items ?? [];
  const users = usersQuery.data?.data?.items ?? [];
  const groups = groupsQuery.data?.data?.items ?? [];
  const roles = rolesQuery.data?.data?.items ?? [];
  const auditLogs = auditQuery.data?.data?.items ?? [];

  const activeTenants = tenants.filter((t) => t.isActive);
  const activeUsers = users.filter((u) => u.isActive);
  const activeGroups = groups.filter((g) => g.isActive);
  const activeRoles = roles.filter((r) => r.isActive);

  const statCards = [
    {
      label: 'Active Tenants',
      value: tenantsQuery.isLoading ? '…' : activeTenants.length,
      sub: 'Total active tenant organizations',
      icon: Building2,
      color: 'text-blue-600',
      bg: 'bg-blue-50',
      path: '/usermanagement/tenants',
    },
    {
      label: 'Active Users',
      value: usersQuery.isLoading ? '…' : activeUsers.length,
      sub: 'Total active users in system',
      icon: Users,
      color: 'text-[#22c55e]',
      bg: 'bg-emerald-50',
      path: '/usermanagement/users',
    },
    {
      label: 'User Groups',
      value: groupsQuery.isLoading ? '…' : activeGroups.length,
      sub: 'Total configured user groups',
      icon: UsersRound,
      color: 'text-purple-600',
      bg: 'bg-purple-50',
      path: '/usermanagement/groups',
    },
    {
      label: 'Roles',
      value: rolesQuery.isLoading ? '…' : activeRoles.length,
      sub: 'Total defined roles',
      icon: ShieldCheck,
      color: 'text-amber-600',
      bg: 'bg-amber-50',
      path: '/usermanagement/roles',
    },
  ];

  return (
    <div className="p-6 space-y-5">
      <div>
        <h1 className="text-gray-900 font-semibold" style={{ fontSize: 18 }}>
          Dashboard
        </h1>
        <p className="text-gray-500 mt-0.5" style={{ fontSize: 13 }}>
          Welcome, {name || 'Guest'}. Overview of your CMMS user management system.
        </p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {statCards.map((stat) => (
          <button
            key={stat.label}
            type="button"
            onClick={() => navigate({ to: stat.path } as { to: string })}
            className="bg-white rounded-xl border border-gray-100 p-5 cursor-pointer hover:shadow-md transition-shadow group text-left w-full"
            style={{ boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }}
          >
            <div className="flex items-start justify-between mb-3">
              <div
                className={`w-10 h-10 rounded-lg ${stat.bg} flex items-center justify-center`}
              >
                <stat.icon size={20} className={stat.color} />
              </div>
              <ArrowRight
                size={13}
                className="text-gray-300 group-hover:text-[#22c55e] transition-colors mt-1"
              />
            </div>
            <div className="text-gray-900 font-bold" style={{ fontSize: 22 }}>
              {stat.value}
            </div>
            <div className="text-gray-600 font-medium mt-0.5" style={{ fontSize: 13 }}>
              {stat.label}
            </div>
            <div className="text-gray-400 mt-0.5" style={{ fontSize: 12 }}>
              {stat.sub}
            </div>
          </button>
        ))}
      </div>

      {/* Recent Activity + System Health */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        <div
          className="xl:col-span-2 bg-white rounded-xl border border-gray-100 p-5"
          style={{ boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }}
        >
          <div className="mb-4">
            <h2 className="text-gray-900 font-semibold" style={{ fontSize: 14 }}>
              Recent Activity
            </h2>
            <p className="text-gray-400 mt-0.5" style={{ fontSize: 12 }}>
              Latest system changes and updates
            </p>
          </div>
          {auditQuery.isLoading && (
            <div className="space-y-3 py-2">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-14 rounded bg-gray-100 animate-pulse" />
              ))}
            </div>
          )}
          {auditQuery.isError && (
            <p className="text-sm text-red-600 py-2">Failed to load recent activity.</p>
          )}
          {!auditQuery.isLoading && !auditQuery.isError && (
            <div className="divide-y divide-gray-50">
              {auditLogs.length === 0 ? (
                <p className="text-gray-500 text-sm py-3">No recent activity.</p>
              ) : (
                auditLogs.map((log) => (
                  <div key={log.auditId} className="flex items-start gap-3 py-3">
                    <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center shrink-0 mt-0.5">
                      <Activity size={13} className="text-gray-500" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <span
                        className={`inline-block px-1.5 py-0.5 rounded font-semibold ${
                          ACTION_COLORS[log.actionType] ?? 'bg-gray-100 text-gray-600'
                        }`}
                        style={{ fontSize: 10 }}
                      >
                        {log.actionType.replace(/_/g, ' ')}
                      </span>
                      <p className="text-gray-600 mt-0.5 truncate" style={{ fontSize: 12 }}>
                        {log.entityName} {log.entityId}
                      </p>
                      <div
                        className="flex items-center gap-2 mt-0.5 text-gray-400"
                        style={{ fontSize: 11 }}
                      >
                        <span className="flex items-center gap-0.5">
                          <Clock size={9} />
                          {timeAgo(log.changedAt)}
                        </span>
                        <span>·</span>
                        <span>{log.changedBy}</span>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        <div
          className="bg-white rounded-xl border border-gray-100 p-5"
          style={{ boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }}
        >
          <div className="mb-4">
            <h2 className="text-gray-900 font-semibold" style={{ fontSize: 14 }}>
              System Health
            </h2>
            <p className="text-[#22c55e] mt-0.5" style={{ fontSize: 12 }}>
              Current system status and metrics
            </p>
          </div>
          <div className="space-y-3">
            <div className="flex justify-between items-baseline">
              <span className="text-gray-700 font-medium" style={{ fontSize: 13 }}>
                Active Users
              </span>
              <span className="text-gray-800 font-semibold tabular-nums" style={{ fontSize: 13 }}>
                {usersQuery.isLoading ? '…' : users.length > 0 ? `${activeUsers.length} / ${users.length}` : '0'}
              </span>
            </div>
            <div className="rounded-full overflow-hidden bg-gray-100" style={{ height: 8 }}>
              <div
                className="h-full rounded-full bg-[#22c55e]"
                style={{
                  width: `${
                    users.length > 0 ? Math.round((activeUsers.length / users.length) * 100) : 0
                  }%`,
                  transition: 'width 600ms ease',
                }}
              />
            </div>
            <div className="flex justify-between items-baseline">
              <span className="text-gray-700 font-medium" style={{ fontSize: 13 }}>
                Tenant Coverage
              </span>
              <span className="text-gray-800 font-semibold tabular-nums" style={{ fontSize: 13 }}>
                {tenantsQuery.isLoading ? '…' : tenants.length}
              </span>
            </div>
          </div>
          <div
            className="mt-3 flex items-center gap-1.5 text-[#22c55e] bg-emerald-50 rounded-lg p-2.5"
            style={{ fontSize: 12 }}
          >
            <CheckCircle2 size={13} />
            All systems operational
          </div>
        </div>
      </div>

      {/* Tenant Overview */}
      <div
        className="bg-white rounded-xl border border-gray-100 p-5"
        style={{ boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }}
      >
        <div className="mb-4">
          <h2 className="text-gray-900 font-semibold" style={{ fontSize: 14 }}>
            Tenant Overview
          </h2>
          <p className="text-gray-400 mt-0.5" style={{ fontSize: 12 }}>
            Active tenant organizations
          </p>
        </div>
        {tenantsQuery.isLoading && (
          <div className="space-y-3 py-2">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-12 rounded bg-gray-100 animate-pulse" />
            ))}
          </div>
        )}
        {tenantsQuery.isError && (
          <p className="text-sm text-red-600 py-2">Failed to load tenants.</p>
        )}
        {!tenantsQuery.isLoading && !tenantsQuery.isError && (
          <div className="divide-y divide-gray-50">
            {activeTenants.length === 0 ? (
              <p className="text-gray-500 text-sm py-3">No active tenants.</p>
            ) : (
              activeTenants.slice(0, 5).map((t) => {
                const tUsers = users.filter((u) => u.tenantId === t.tenantId && u.isActive).length;
                const tGroups = groups.filter((g) => g.tenantId === t.tenantId && g.isActive).length;
                return (
                  <div key={t.tenantId} className="flex items-center justify-between py-3">
                    <div className="flex items-center gap-3">
                      <div
                        className="w-8 h-8 rounded-lg flex items-center justify-center text-white font-semibold"
                        style={{ fontSize: 12, backgroundColor: '#0d2040' }}
                      >
                        {(t.tenantCode ?? t.tenantName).slice(0, 2).toUpperCase()}
                      </div>
                      <div>
                        <p className="text-gray-800 font-medium" style={{ fontSize: 13 }}>
                          {t.tenantName}
                        </p>
                        <p className="text-[#22c55e]" style={{ fontSize: 11 }}>
                          {t.tenantCode ?? ''}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-6 text-gray-500" style={{ fontSize: 12 }}>
                      <div className="text-center">
                        <div className="text-gray-800 font-semibold" style={{ fontSize: 13 }}>
                          {tUsers}
                        </div>
                        <div>Users</div>
                      </div>
                      <div className="text-center">
                        <div className="text-gray-800 font-semibold" style={{ fontSize: 13 }}>
                          {tGroups}
                        </div>
                        <div>Groups</div>
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        )}
      </div>
    </div>
  );
}
