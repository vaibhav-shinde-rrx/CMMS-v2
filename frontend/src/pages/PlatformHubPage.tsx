import { useEffect, useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import {
  Users,
  Monitor,
  BarChart3,
  Bell,
  ArrowRight,
  Building2,
  ShieldCheck,
  Activity,
} from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { canAccessUserManagement } from '@/utils/role-label';
import { listTenants } from '@/client/tenants';
import { listUsers } from '@/client/users';
import { listUserGroups } from '@/client/user-groups';
import { listRoles } from '@/client/roles';

type ModuleId = 'user-management' | 'asset-monitoring' | 'reports' | 'alerts';

type ModuleDef = {
  id: ModuleId;
  title: string;
  description: string;
  icon: typeof Users;
  iconBg: string;
  iconColor: string;
  stats: { label: string; value: string }[];
  cta: string;
  path: string;
  available: boolean;
};

type QuickStat = {
  label: string;
  value: number;
  icon: typeof Building2;
  color: string;
  bg: string;
};

export function PlatformHubPage() {
  const { user, isLoading: authLoading } = useAuth();
  const navigate = useNavigate();
  const showUserMgmt = canAccessUserManagement(user ?? null);

  const [counts, setCounts] = useState<{
    tenants: number;
    users: number;
    groups: number;
    roles: number;
  } | null>(null);

  useEffect(() => {
    if (!showUserMgmt || !user) {
      setCounts({ tenants: 0, users: 0, groups: 0, roles: 0 });
      return;
    }
    const tenantId = user.tenant_id && !user.is_system_user ? user.tenant_id : undefined;
    const opts = { pageNumber: 1, pageSize: 1 };
    const tenantOpts = { ...opts };
    const scopedOpts = tenantId ? { ...opts, tenantId } : opts;

    Promise.all([
      listTenants(tenantOpts),
      listUsers({ ...scopedOpts, tenantId: user.is_system_user ? undefined : user.tenant_id }),
      listUserGroups(scopedOpts),
      listRoles(scopedOpts),
    ])
      .then(([t, u, g, r]) => {
        setCounts({
          tenants: t.data?.totalCount ?? 0,
          users: u.data?.totalCount ?? 0,
          groups: g.data?.totalCount ?? 0,
          roles: r.data?.totalCount ?? 0,
        });
      })
      .catch(() => {
        setCounts({ tenants: 0, users: 0, groups: 0, roles: 0 });
      });
  }, [showUserMgmt, user?.tenant_id, user?.is_system_user]);

  const displayName =
    user?.first_name != null && user.first_name !== ''
      ? user.first_name
      : [user?.first_name, user?.last_name].filter(Boolean).join(' ') || user?.email || '';

  const umStats =
    showUserMgmt && counts != null
      ? [
          { label: 'Total Users', value: String(counts.users) },
          { label: 'Active Tenants', value: String(counts.tenants) },
          { label: 'Roles', value: String(counts.roles) },
          { label: 'Groups', value: String(counts.groups) },
        ]
      : [
          { label: 'Total Users', value: '—' },
          { label: 'Active Tenants', value: '—' },
          { label: 'Roles', value: '—' },
          { label: 'Groups', value: '—' },
        ];

  const modules: ModuleDef[] = [
    {
      id: 'user-management',
      title: 'User Management',
      description: 'Manage tenants, users, roles and permissions',
      icon: Users,
      iconBg: 'bg-blue-50',
      iconColor: 'text-blue-500',
      stats: umStats,
      cta: 'Manage',
      path: '/usermanagement/dashboard',
      available: showUserMgmt,
    },
    {
      id: 'asset-monitoring',
      title: 'Asset Monitoring',
      description: 'Monitor industrial equipment and sensors',
      icon: Monitor,
      iconBg: 'bg-emerald-50',
      iconColor: 'text-emerald-500',
      stats: [
        { label: 'Assets', value: '248' },
        { label: 'Online', value: '231' },
      ],
      cta: 'View Assets',
      path: '#',
      available: false,
    },
    {
      id: 'reports',
      title: 'Reports & Analytics',
      description: 'Dashboards, trends, and custom reports',
      icon: BarChart3,
      iconBg: 'bg-purple-50',
      iconColor: 'text-purple-500',
      stats: [
        { label: 'Reports', value: '34' },
        { label: 'Scheduled', value: '12' },
      ],
      cta: 'View Reports',
      path: '#',
      available: false,
    },
    {
      id: 'alerts',
      title: 'Alerts & Notifications',
      description: 'Configure and manage alert rules',
      icon: Bell,
      iconBg: 'bg-amber-50',
      iconColor: 'text-amber-500',
      stats: [
        { label: 'Active Alerts', value: '1' },
        { label: 'Rules', value: '25' },
      ],
      cta: 'Manage Alerts',
      path: '#',
      available: false,
    },
  ];

  const quickStats: QuickStat[] = [
    {
      label: 'Active Tenants',
      value: counts?.tenants ?? 0,
      icon: Building2,
      color: 'text-blue-500',
      bg: 'bg-blue-50',
    },
    {
      label: 'Total Users',
      value: counts?.users ?? 0,
      icon: Users,
      color: 'text-emerald-500',
      bg: 'bg-emerald-50',
    },
    {
      label: 'User Groups',
      value: counts?.groups ?? 0,
      icon: Activity,
      color: 'text-purple-500',
      bg: 'bg-purple-50',
    },
    {
      label: 'Active Roles',
      value: counts?.roles ?? 0,
      icon: ShieldCheck,
      color: 'text-amber-500',
      bg: 'bg-amber-50',
    },
  ];

  const handleModuleClick = (mod: ModuleDef) => {
    if (!mod.available) return;
    if (mod.path.startsWith('/')) {
      navigate({ to: mod.path });
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl text-gray-900 font-bold">Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">
          Welcome back
          {authLoading ? '…' : displayName ? `, ${displayName}` : ''}
          . Here's an overview of your platform.
        </p>
      </div>

      {/* Module Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {modules.map((mod) => (
          <div
            key={mod.id}
            className={`bg-white rounded-2xl border border-gray-100 shadow-sm p-5 flex flex-col transition-all duration-200 ${
              mod.available
                ? 'hover:shadow-md hover:border-gray-200 cursor-pointer'
                : 'opacity-70'
            }`}
          >
            <div
              className={`w-10 h-10 rounded-xl ${mod.iconBg} flex items-center justify-center mb-4`}
            >
              <mod.icon size={20} className={mod.iconColor} />
            </div>
            <p className="text-sm text-gray-900 font-semibold mb-1">{mod.title}</p>
            <p className="text-xs text-gray-400 mb-4 leading-relaxed">{mod.description}</p>
            <div className="flex flex-wrap gap-x-4 gap-y-1 mb-5">
              {mod.stats.map((s) => (
                <div key={s.label} className="flex items-center gap-1 text-xs text-gray-500">
                  <span className="font-semibold text-gray-800">{s.value}</span>
                  <span>{s.label}</span>
                </div>
              ))}
            </div>
            <div className="mt-auto">
              <button
                type="button"
                onClick={() => handleModuleClick(mod)}
                disabled={!mod.available}
                className={`w-full py-2.5 text-sm font-medium rounded-xl transition-colors flex items-center justify-center gap-1.5 ${
                  mod.available
                    ? 'bg-[#22c55e] hover:bg-[#16a34a] text-white'
                    : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                }`}
              >
                {mod.cta}
                {mod.available && <ArrowRight size={13} />}
                {!mod.available && (
                  <span className="text-[10px] ml-1 bg-gray-200 text-gray-500 px-1.5 py-0.5 rounded-full">
                    Coming Soon
                  </span>
                )}
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Stats Row */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        {quickStats.map((stat) => (
          <div
            key={stat.label}
            className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex items-center gap-3"
          >
            <div
              className={`w-9 h-9 rounded-xl ${stat.bg} flex items-center justify-center shrink-0`}
            >
              <stat.icon size={17} className={stat.color} />
            </div>
            <div>
              <div className="text-xl text-gray-900 font-bold">
                {counts === null && showUserMgmt ? '…' : stat.value}
              </div>
              <div className="text-xs text-gray-500">{stat.label}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
