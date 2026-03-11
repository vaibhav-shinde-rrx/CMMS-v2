import { createContext, useCallback, useContext, useState, type ReactNode } from 'react';

type TenantScopeContextValue = {
  selectedTenantId: string | null;
  setSelectedTenantId: (id: string | null) => void;
};

const TenantScopeContext = createContext<TenantScopeContextValue | null>(null);

export function TenantScopeProvider({ children }: { children: ReactNode }) {
  const [selectedTenantId, setSelectedTenantId] = useState<string | null>(null);
  const setter = useCallback((id: string | null) => setSelectedTenantId(id), []);
  const value: TenantScopeContextValue = { selectedTenantId, setSelectedTenantId: setter };
  return (
    <TenantScopeContext.Provider value={value}>{children}</TenantScopeContext.Provider>
  );
}

export function useTenantScope(): TenantScopeContextValue {
  const ctx = useContext(TenantScopeContext);
  if (!ctx) throw new Error('useTenantScope must be used within TenantScopeProvider');
  return ctx;
}
