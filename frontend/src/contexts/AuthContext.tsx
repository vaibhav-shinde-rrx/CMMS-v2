import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import { setApiTokenProvider } from '@/lib/api-client';
import * as authClient from '@/client/auth';
import type { CurrentUserResponse } from '@/client/types';
import { getRoleLabel } from '@/utils/role-label';

type AuthState = {
  user: CurrentUserResponse | null;
  permissions: string[];
  roleLabel: string;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
};

type AuthContextValue = AuthState & {
  login: (email: string, password: string) => Promise<{ ok: boolean; error?: string }>;
  logout: () => Promise<void>;
  clearError: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

/**
 * Session storage keys for tokens returned by POST /api/v1/auth/login.
 * access_token is used for Bearer auth; refresh_token is stored when API returns it (future refresh flow).
 */
const TOKEN_KEY = 'cmms_access_token';
const REFRESH_TOKEN_KEY = 'cmms_refresh_token';

function readStoredToken(): string | null {
  try {
    return sessionStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

function clearStoredToken(): void {
  try {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(REFRESH_TOKEN_KEY);
  } catch {
    // ignore
  }
}

function storeToken(token: string): void {
  try {
    sessionStorage.setItem(TOKEN_KEY, token);
  } catch {
    // ignore
  }
}

function storeRefreshToken(token: string): void {
  try {
    sessionStorage.setItem(REFRESH_TOKEN_KEY, token);
  } catch {
    // ignore
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    user: null,
    permissions: [],
    roleLabel: 'User',
    isAuthenticated: false,
    isLoading: true,
    error: null,
  });

  const fetchUser = useCallback(async (_token: string) => {
    setApiTokenProvider(() => readStoredToken());
    const { data, error, status } = await authClient.getMe();
    if (error || !data) {
      if (status === 401) {
        clearStoredToken();
        setApiTokenProvider(() => null);
      }
      return null;
    }
    return data;
  }, []);

  useEffect(() => {
    if (!readStoredToken()) {
      setApiTokenProvider(() => null);
      setState((s) => ({ ...s, isLoading: false, isAuthenticated: false }));
      return;
    }
    setApiTokenProvider(() => readStoredToken());
    authClient.getMe().then(({ data, error, status }) => {
      if (status === 401 || error || !data) {
        clearStoredToken();
        setApiTokenProvider(() => null);
        setState((s) => ({
          ...s,
          user: null,
          permissions: [],
          roleLabel: 'User',
          isAuthenticated: false,
          isLoading: false,
        }));
        return;
      }
      setState((s) => ({
        ...s,
        user: data,
        permissions: data.permissions,
        roleLabel: getRoleLabel(data),
        isAuthenticated: true,
        isLoading: false,
      }));
    });
  }, []);

  const login = useCallback(
    async (email: string, password: string): Promise<{ ok: boolean; error?: string }> => {
      setState((s) => ({ ...s, error: null }));
      const { data, error, status } = await authClient.login(email, password);
      if (error) {
        const message = status === 401 ? 'Invalid email or password.' : error.message ?? 'Login failed.';
        setState((s) => ({ ...s, error: message }));
        return { ok: false, error: message };
      }
      if (!data?.access_token) {
        setState((s) => ({ ...s, error: 'Login failed.' }));
        return { ok: false, error: 'Login failed.' };
      }
      storeToken(data.access_token);
      if (data.refresh_token) {
        storeRefreshToken(data.refresh_token);
      }
      setApiTokenProvider(() => readStoredToken());
      const user = await fetchUser(data.access_token);
      if (!user) {
        clearStoredToken();
        setState((s) => ({ ...s, error: 'Could not load user.' }));
        return { ok: false, error: 'Could not load user.' };
      }
      setState((s) => ({
        ...s,
        user,
        permissions: user.permissions,
        roleLabel: getRoleLabel(user),
        isAuthenticated: true,
        error: null,
      }));
      return { ok: true };
    },
    [fetchUser]
  );

  const logout = useCallback(async () => {
    const token = readStoredToken();
    if (token) {
      try {
        await authClient.logout(token);
      } catch {
        // ignore
      }
    }
    clearStoredToken();
    setApiTokenProvider(() => null);
    setState({
      user: null,
      permissions: [],
      roleLabel: 'User',
      isAuthenticated: false,
      isLoading: false,
      error: null,
    });
  }, []);

  const clearError = useCallback(() => {
    setState((s) => ({ ...s, error: null }));
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      ...state,
      login,
      logout,
      clearError,
    }),
    [state, login, logout, clearError]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
