import { apiClient } from './api-client';
import type { CreateUserRequest, UserResponse } from '../models/user';

export async function createUser(request: CreateUserRequest): Promise<UserResponse> {
  const response = await apiClient.post<UserResponse>('/users', request);
  return response.data;
}
