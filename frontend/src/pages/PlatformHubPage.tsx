import { useAuth } from '@/contexts/AuthContext';
import { canAccessUserManagement } from '@/utils/role-label';

export function PlatformHubPage() {
  const { user, isLoading } = useAuth();
  const showUserMgmt = canAccessUserManagement(user ?? null);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-muted">Loading…</p>
      </div>
    );
  }

  const name = user ? [user.first_name, user.last_name].filter(Boolean).join(' ') || user.email : '';

  return (
    <div className="min-h-screen bg-surface">
      <header className="h-16 bg-primary flex items-center px-6">
        <img src="/perceptiv.svg" alt="Perceptiv" className="h-8 w-auto" />
      </header>
      <main className="p-6 max-w-4xl mx-auto">
        <h1 className="text-2xl font-semibold text-foreground mb-6">
          Welcome back, {name || 'User'}
        </h1>
        <div className="grid gap-4 sm:grid-cols-2">
          {showUserMgmt && (
            <div className="p-6 rounded-lg border border-border bg-white shadow-sm">
              <h2 className="text-lg font-medium text-foreground">User Management</h2>
              <p className="text-sm text-muted mt-1">Manage tenants, users, groups, and roles.</p>
              <a
                href="/usermanagement/dashboard"
                className="mt-4 inline-block px-4 py-2 rounded bg-accent text-white text-sm font-medium hover:bg-accent-light"
              >
                Manage
              </a>
            </div>
          )}
          <div className="p-6 rounded-lg border border-border bg-white opacity-80">
            <h2 className="text-lg font-medium text-foreground">Asset Monitoring</h2>
            <p className="text-sm text-muted mt-1">Coming soon.</p>
            <span className="mt-4 inline-block px-4 py-2 rounded bg-gray-200 text-gray-500 text-sm cursor-not-allowed">
              Coming Soon
            </span>
          </div>
          <div className="p-6 rounded-lg border border-border bg-white opacity-80">
            <h2 className="text-lg font-medium text-foreground">Reports and Analytics</h2>
            <p className="text-sm text-muted mt-1">Coming soon.</p>
            <span className="mt-4 inline-block px-4 py-2 rounded bg-gray-200 text-gray-500 text-sm cursor-not-allowed">
              Coming Soon
            </span>
          </div>
          <div className="p-6 rounded-lg border border-border bg-white opacity-80">
            <h2 className="text-lg font-medium text-foreground">Alerts and Notifications</h2>
            <p className="text-sm text-muted mt-1">Coming soon.</p>
            <span className="mt-4 inline-block px-4 py-2 rounded bg-gray-200 text-gray-500 text-sm cursor-not-allowed">
              Coming Soon
            </span>
          </div>
        </div>
      </main>
    </div>
  );
}
