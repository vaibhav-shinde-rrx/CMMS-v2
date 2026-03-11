import { useState, useEffect } from 'react';
import { listPermissions } from '@/client/permissions';
import { ErrorBanner } from '@/components/shared/ErrorBanner';
import type { ApiErrorBody, PermissionListItem } from '@/client/types';

export function PermissionsPage() {
  const [items, setItems] = useState<PermissionListItem[]>([]);
  const [error, setError] = useState<ApiErrorBody | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    listPermissions({ pageNumber: 1, pageSize: 100 })
      .then(({ data, error: err }) => {
        if (err) setError(err);
        else if (data) {
          setItems(data.items);
          setError(null);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <h1 className="text-xl font-semibold text-foreground mb-4">Permissions</h1>
      <ErrorBanner error={error} onDismiss={() => setError(null)} />
      {loading ? (
        <p className="text-muted">Loading…</p>
      ) : (
        <div className="overflow-x-auto border border-border rounded">
          <table className="min-w-full text-sm">
            <thead className="bg-surface border-b border-border">
              <tr>
                <th className="text-left px-4 py-2 font-medium">Module</th>
                <th className="text-left px-4 py-2 font-medium">Permission key</th>
                <th className="text-left px-4 py-2 font-medium">Name</th>
              </tr>
            </thead>
            <tbody>
              {items.map((p) => (
                <tr key={p.modulePermissionId} className="border-b border-border last:border-0">
                  <td className="px-4 py-2">{p.moduleName}</td>
                  <td className="px-4 py-2">{p.permissionKey}</td>
                  <td className="px-4 py-2">{p.permissionName}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
