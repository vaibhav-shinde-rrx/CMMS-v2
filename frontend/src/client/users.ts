import { apiGet, apiPost, apiPut, apiPatch } from '@/lib/api-client';
import type {
  PaginatedResponse,
  UserListItem,
  UserDetail,
  UserCreateBody,
  UserUpdateBody,
  UserStatusBody,
} from '@/client/types';

export interface ListUsersParams {
  pageNumber: number;
  pageSize: number;
  tenantId?: string;
  search?: string;
  isActive?: boolean;
  groupId?: string;
}

export function listUsers(params: ListUsersParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.tenantId != null) sp.set('tenantId', params.tenantId);
  if (params.search != null && params.search !== '') sp.set('search', params.search);
  if (params.isActive != null) sp.set('isActive', String(params.isActive));
  if (params.groupId != null) sp.set('groupId', params.groupId);
  return apiGet<PaginatedResponse<UserListItem>>(`/users?${sp}`);
}

export function getUser(userId: string) {
  return apiGet<UserDetail>(`/users/${userId}`);
}

export function createUser(body: UserCreateBody) {
  return apiPost<UserDetail>('/users', body);
}

export function updateUser(userId: string, body: UserUpdateBody) {
  return apiPut<UserDetail>(`/users/${userId}`, body);
}

export function setUserStatus(userId: string, body: UserStatusBody) {
  return apiPatch<UserDetail>(`/users/${userId}/status`, body);
}
