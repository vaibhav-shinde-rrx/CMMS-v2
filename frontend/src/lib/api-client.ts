/**
 * API client base: fetch with /api prefix and optional Bearer token.
 * Token is set by AuthContext; use getApiClient() from components.
 */

import type { ApiErrorBody } from '@/client/types';

const API_BASE = '/api/v1';

export function getApiBase(): string {
  return API_BASE;
}

export type TokenProvider = () => string | null;

let tokenProvider: TokenProvider = () => null;

export function setApiTokenProvider(provider: TokenProvider): void {
  tokenProvider = provider;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<{ data?: T; error?: ApiErrorBody; status: number }> {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const token = tokenProvider();
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  };
  if (token) {
    (headers as Record<string, string>)['Authorization'] = `Bearer ${token}`;
  }
  const res = await fetch(url, { ...options, headers });
  const contentType = res.headers.get('content-type');
  const isJson = contentType?.includes('application/json');
  let body: unknown = null;
  if (isJson && res.body) {
    try {
      body = await res.json();
    } catch {
      body = null;
    }
  }
  if (!res.ok) {
    const errorBody =
      body && typeof body === 'object' && 'errorCode' in body && 'message' in body
        ? (body as ApiErrorBody)
        : { errorCode: 'UNKNOWN', message: res.statusText || 'Request failed' };
    return { error: errorBody, status: res.status };
  }
  return { data: body as T, status: res.status };
}

export async function apiGet<T>(path: string): Promise<{ data?: T; error?: ApiErrorBody; status: number }> {
  return apiRequest<T>(path, { method: 'GET' });
}

export async function apiPost<T>(path: string, body: unknown): Promise<{ data?: T; error?: ApiErrorBody; status: number }> {
  return apiRequest<T>(path, { method: 'POST', body: JSON.stringify(body) });
}

export async function apiPut<T>(path: string, body: unknown): Promise<{ data?: T; error?: ApiErrorBody; status: number }> {
  return apiRequest<T>(path, { method: 'PUT', body: JSON.stringify(body) });
}

export async function apiPatch<T>(path: string, body: unknown): Promise<{ data?: T; error?: ApiErrorBody; status: number }> {
  return apiRequest<T>(path, { method: 'PATCH', body: JSON.stringify(body) });
}

export async function apiDelete(path: string): Promise<{ error?: ApiErrorBody; status: number }> {
  return apiRequest(path, { method: 'DELETE' });
}
