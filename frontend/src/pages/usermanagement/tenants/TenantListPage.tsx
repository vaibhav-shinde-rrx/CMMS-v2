import { useState, useEffect, useCallback } from 'react';
import { listTenants, createTenant, setTenantStatus } from '@/client/tenants';
import { ErrorBanner } from '@/components/shared/ErrorBanner';
import type { ApiErrorBody, TenantListItem } from '@/client/types';

const PAGE_SIZE = 10;

export function TenantListPage() {
  const [items, setItems] = useState<TenantListItem[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [pageNumber, setPageNumber] = useState(1);
  const [search, setSearch] = useState('');
  const [isActive, setIsActive] = useState<boolean | undefined>(undefined);
  const [error, setError] = useState<ApiErrorBody | null>(null);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [statusLoading, setStatusLoading] = useState<string | null>(null);

  const fetchList = useCallback(() => {
    setLoading(true);
    listTenants({
      pageNumber,
      pageSize: PAGE_SIZE,
      search: search || undefined,
      isActive,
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
  }, [pageNumber, search, isActive]);

  useEffect(() => {
    fetchList();
  }, [fetchList]);

  const totalPages = Math.max(1, Math.ceil(totalCount / PAGE_SIZE));

  const handleStatus = (t: TenantListItem) => {
    setStatusLoading(t.tenantId);
    setTenantStatus(t.tenantId, {
      isActive: !t.isActive,
      updatedAt: t.updatedAt ?? null,
    })
      .then(({ data, error: err }) => {
        if (err) {
          setError(err);
          return;
        }
        if (data) fetchList();
      })
      .finally(() => setStatusLoading(null));
  };

  return (
    <div>
      <h1 className="text-xl font-semibold text-foreground mb-4">Tenants</h1>
      <ErrorBanner error={error} onDismiss={() => setError(null)} />
      <div className="mb-4 flex flex-wrap gap-4 items-center">
        <input
          type="search"
          placeholder="Search by name"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="border border-border rounded px-3 py-1.5 text-sm"
        />
        <label className="flex items-center gap-2 text-sm">
          <select
            value={isActive === undefined ? '' : String(isActive)}
            onChange={(e) => setIsActive(e.target.value === '' ? undefined : e.target.value === 'true')}
            className="border border-border rounded px-2 py-1 text-sm"
          >
            <option value="">All</option>
            <option value="true">Active</option>
            <option value="false">Inactive</option>
          </select>
          Status
        </label>
        <button
          type="button"
          onClick={() => setCreateOpen(true)}
          className="px-4 py-2 rounded bg-accent text-white text-sm font-medium hover:bg-accent-light"
        >
          Create tenant
        </button>
      </div>
      {loading ? (
        <p className="text-muted">Loading…</p>
      ) : (
        <>
          <div className="overflow-x-auto border border-border rounded">
            <table className="min-w-full text-sm">
              <thead className="bg-surface border-b border-border">
                <tr>
                  <th className="text-left px-4 py-2 font-medium">Name</th>
                  <th className="text-left px-4 py-2 font-medium">Code</th>
                  <th className="text-left px-4 py-2 font-medium">Contact</th>
                  <th className="text-left px-4 py-2 font-medium">Status</th>
                  <th className="text-left px-4 py-2 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((t) => (
                  <tr key={t.tenantId} className="border-b border-border last:border-0">
                    <td className="px-4 py-2">{t.tenantName}</td>
                    <td className="px-4 py-2">{t.tenantCode}</td>
                    <td className="px-4 py-2">{t.primaryContactEmail}</td>
                    <td className="px-4 py-2">{t.isActive ? 'Active' : 'Inactive'}</td>
                    <td className="px-4 py-2">
                      <button
                        type="button"
                        disabled={statusLoading === t.tenantId}
                        onClick={() => handleStatus(t)}
                        className="text-accent text-sm hover:underline disabled:opacity-50"
                      >
                        {statusLoading === t.tenantId ? '…' : t.isActive ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 flex items-center gap-4 text-sm text-muted">
            <span>
              Page {pageNumber} of {totalPages} ({totalCount} total)
            </span>
            <button
              type="button"
              disabled={pageNumber <= 1}
              onClick={() => setPageNumber((p) => p - 1)}
              className="text-accent disabled:opacity-50"
            >
              Previous
            </button>
            <button
              type="button"
              disabled={pageNumber >= totalPages}
              onClick={() => setPageNumber((p) => p + 1)}
              className="text-accent disabled:opacity-50"
            >
              Next
            </button>
          </div>
        </>
      )}
      {createOpen && (
        <TenantCreateForm
          onClose={() => setCreateOpen(false)}
          onSuccess={() => {
            setCreateOpen(false);
            setError(null);
            fetchList();
          }}
          onError={setError}
        />
      )}
    </div>
  );
}

function TenantCreateForm({
  onClose,
  onSuccess,
  onError,
}: {
  onClose: () => void;
  onSuccess: () => void;
  onError: (e: ApiErrorBody) => void;
}) {
  const [tenantName, setTenantName] = useState('');
  const [description, setDescription] = useState('');
  const [primaryContactName, setPrimaryContactName] = useState('');
  const [primaryContactEmail, setPrimaryContactEmail] = useState('');
  const [primaryContactPhone, setPrimaryContactPhone] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!tenantName.trim() || !primaryContactName.trim() || !primaryContactEmail.trim() || !primaryContactPhone.trim()) return;
    setSubmitting(true);
    createTenant({
      tenantName: tenantName.trim(),
      description: description.trim() || undefined,
      primaryContactName: primaryContactName.trim(),
      primaryContactEmail: primaryContactEmail.trim(),
      primaryContactPhone: primaryContactPhone.trim(),
    })
      .then(({ data, error: err }) => {
        if (err) {
          onError(err);
          return;
        }
        if (data) onSuccess();
      })
      .finally(() => setSubmitting(false));
  };

  return (
    <div className="fixed inset-0 z-10 flex items-center justify-center bg-black/50" role="dialog" aria-modal="true">
      <div className="bg-white rounded-lg shadow-lg p-6 max-w-md w-full mx-4">
        <h2 className="text-lg font-semibold text-foreground mb-4">Create tenant</h2>
        <form onSubmit={handleSubmit} className="space-y-3">
          <label className="block text-sm">
            Tenant name *
            <input
              type="text"
              value={tenantName}
              onChange={(e) => setTenantName(e.target.value)}
              className="mt-1 w-full border border-border rounded px-3 py-1.5"
              required
              maxLength={150}
            />
          </label>
          <label className="block text-sm">
            Description
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="mt-1 w-full border border-border rounded px-3 py-1.5"
            />
          </label>
          <label className="block text-sm">
            Primary contact name *
            <input
              type="text"
              value={primaryContactName}
              onChange={(e) => setPrimaryContactName(e.target.value)}
              className="mt-1 w-full border border-border rounded px-3 py-1.5"
              required
            />
          </label>
          <label className="block text-sm">
            Primary contact email *
            <input
              type="email"
              value={primaryContactEmail}
              onChange={(e) => setPrimaryContactEmail(e.target.value)}
              className="mt-1 w-full border border-border rounded px-3 py-1.5"
              required
            />
          </label>
          <label className="block text-sm">
            Primary contact phone *
            <input
              type="text"
              value={primaryContactPhone}
              onChange={(e) => setPrimaryContactPhone(e.target.value)}
              className="mt-1 w-full border border-border rounded px-3 py-1.5"
              required
            />
          </label>
          <div className="flex gap-2 justify-end pt-2">
            <button type="button" onClick={onClose} className="px-3 py-1.5 rounded border border-border text-sm">
              Cancel
            </button>
            <button type="submit" disabled={submitting} className="px-3 py-1.5 rounded bg-accent text-white text-sm disabled:opacity-50">
              {submitting ? 'Creating…' : 'Create'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
