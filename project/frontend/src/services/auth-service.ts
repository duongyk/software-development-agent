import type { AuthenticatedUser, CsrfTokenResponse, LoginRequest } from '../models/auth';
import { apiClient, setCsrfToken } from './api-client';

export async function refreshCsrfToken(): Promise<void> {
  const response = await apiClient.get<CsrfTokenResponse>('/auth/csrf');
  setCsrfToken(response.data);
}

export async function login(request: LoginRequest): Promise<AuthenticatedUser> {
  await refreshCsrfToken();
  const response = await apiClient.post<AuthenticatedUser>('/auth/login', request);
  await refreshCsrfToken();
  return response.data;
}

export async function getCurrentUser(): Promise<AuthenticatedUser> {
  const response = await apiClient.get<AuthenticatedUser>('/auth/me');
  return response.data;
}

export async function logout(): Promise<void> {
  await refreshCsrfToken();
  await apiClient.post('/auth/logout');
  setCsrfToken(null);
}
