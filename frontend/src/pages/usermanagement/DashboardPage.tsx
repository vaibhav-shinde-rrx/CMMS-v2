import { useAuth } from '@/contexts/AuthContext';

export function DashboardPage() {
  const { user } = useAuth();
  const name = user ? [user.first_name, user.last_name].filter(Boolean).join(' ') || user.email : '';

  return (
    <div>
      <h1 className="text-xl font-semibold text-foreground mb-4">Dashboard</h1>
      <p className="text-muted mb-4">Welcome, {name}.</p>
      <div>
        <h2 className="text-sm font-medium text-foreground mb-2">Effective permissions</h2>
        <ul className="list-disc list-inside text-sm text-muted">
          {(user?.permissions?.length ? user.permissions : ['(none)']).map((p) => (
            <li key={p}>{p}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
