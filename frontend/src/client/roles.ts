import { apiGet, apiPost, apiPut, apiPatch } from '@/lib/api-client';
import type {
  PaginatedResponse,
  RoleListItem,
  RoleDetail,
  RoleCreateBody,
  RoleUpdateBody,
  RoleStatusBody,
} from '@/client/types';

export interface ListRolesParams {
  pageNumber: number;
  pageSize: number;
  tenantId?: string;
  search?: string;
  isActive?: boolean;
}

export function listRoles(params: ListRolesParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.tenantId != null) sp.set('tenantId', params.tenantId);
  if (params.search != null && params.search !== '') sp.set('search', params.search);
  if (params.isActive != null) sp.set('isActive', String(params.isActive));
  return apiGet<PaginatedResponse<RoleListItem>>(`/roles?${sp}`);
}

export function getRole(roleId: string) {
  return apiGet<RoleDetail>(`/roles/${roleId}`);
}

export function createRole(body: RoleCreateBody) {
  return apiPost<RoleDetail>('/roles', body);
}

export function updateRole(roleId: string, body: RoleUpdateBody) {
  return apiPut<RoleDetail>(`/roles/${roleId}`, body);
}

export function setRoleStatus(roleId: string, body: RoleStatusBody) {
  return apiPatch<RoleDetail>(`/roles/${roleId}/status`, body);
}
