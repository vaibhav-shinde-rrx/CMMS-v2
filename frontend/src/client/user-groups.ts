import { apiGet, apiPost, apiPut, apiPatch } from '@/lib/api-client';
import type {
  PaginatedResponse,
  UserGroupListItem,
  UserGroupDetail,
  UserGroupCreateBody,
  UserGroupUpdateBody,
  UserGroupStatusBody,
} from '@/client/types';

export interface ListUserGroupsParams {
  pageNumber: number;
  pageSize: number;
  tenantId?: string;
  search?: string;
  isActive?: boolean;
}

export function listUserGroups(params: ListUserGroupsParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.tenantId != null) sp.set('tenantId', params.tenantId);
  if (params.search != null && params.search !== '') sp.set('search', params.search);
  if (params.isActive != null) sp.set('isActive', String(params.isActive));
  return apiGet<PaginatedResponse<UserGroupListItem>>(`/user-groups?${sp}`);
}

export function getUserGroup(groupId: string) {
  return apiGet<UserGroupDetail>(`/user-groups/${groupId}`);
}

export function createUserGroup(body: UserGroupCreateBody) {
  return apiPost<UserGroupDetail>('/user-groups', body);
}

export function updateUserGroup(groupId: string, body: UserGroupUpdateBody) {
  return apiPut<UserGroupDetail>(`/user-groups/${groupId}`, body);
}

export function setUserGroupStatus(groupId: string, body: UserGroupStatusBody) {
  return apiPatch<UserGroupDetail>(`/user-groups/${groupId}/status`, body);
}
