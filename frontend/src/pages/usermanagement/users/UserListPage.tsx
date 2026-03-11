import { useState, useEffect } from 'react';
import { listUsers } from '@/client/users';
import { useTenantScope } from '@/contexts/TenantScopeContext';
import { ErrorBanner } from '@/components/shared/ErrorBanner';
import type { ApiErrorBody, UserListItem } from '@/client/types';

export function UserListPage() {
  const { selectedTenantId } = useTenantScope();
  const [items, setItems] = useState<UserListItem[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [pageNumber, setPageNumber] = useState(1);
  const pageSize = 10;
  const [error, setError] = useState<ApiErrorBody | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    listUsers({
      pageNumber,
      pageSize,
      tenantId: selectedTenantId ?? undefined,
    })
      .then(({ data, error: err }) => {
        if (err) setError(err);
        else if (data) {
          setItems(data.items);
          setTotalCount(data.totalCount);
          setError(null);
        }
      })
      .finally(() => setLoading(false));
  }, [pageNumber, selectedTenantId]);

  const totalPages = Math.max(1, Math.ceil(totalCount / pageSize));

  return (
    <div>
      <h1 className="text-xl font-semibold text-foreground mb-4">Users</h1>
      <ErrorBanner error={error} onDismiss={() => setError(null)} />
      {loading ? (
        <p className="text-muted">Loading…</p>
      ) : (
        <>
          <div className="overflow-x-auto border border-border rounded">
            <table className="min-w-full text-sm">
              <thead className="bg-surface border-b border-border">
                <tr>
                  <th className="text-left px-4 py-2 font-medium">Name</th>
                  <th className="text-left px-4 py-2 font-medium">Email</th>
                  <th className="text-left px-4 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {items.map((u) => (
                  <tr key={u.userId} className="border-b border-border last:border-0">
                    <td className="px-4 py-2">{u.firstName} {u.lastName}</td>
                    <td className="px-4 py-2">{u.email}</td>
                    <td className="px-4 py-2">{u.isActive ? 'Active' : 'Inactive'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 flex items-center gap-4 text-sm text-muted">
            <span>Page {pageNumber} of {totalPages} ({totalCount} total)</span>
            <button type="button" disabled={pageNumber <= 1} onClick={() => setPageNumber((p) => p - 1)} className="text-accent disabled:opacity-50">Previous</button>
            <button type="button" disabled={pageNumber >= totalPages} onClick={() => setPageNumber((p) => p + 1)} className="text-accent disabled:opacity-50">Next</button>
          </div>
        </>
      )}
    </div>
  );
}
