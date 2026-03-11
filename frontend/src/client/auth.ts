import { apiPost, apiGet } from '@/lib/api-client';
import type { TokenResponse, CurrentUserResponse } from '@/client/types';

export async function login(email: string, password: string) {
  return apiPost<TokenResponse>('/auth/login', { email, password });
}

export async function logout(refreshToken?: string) {
  return apiPost<unknown>('/auth/logout', { refresh_token: refreshToken ?? '' });
}

export async function getMe() {
  return apiGet<CurrentUserResponse>('/users/me');
}
