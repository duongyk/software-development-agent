import type { AuthRole } from './auth';

export interface CreateUserRequest {
  name: string;
  email: string;
  password: string;
  role: AuthRole;
}

export interface UserResponse {
  id: string;
  name: string;
  email: string;
  status: string;
  role: AuthRole;
  createdAt: string;
  updatedAt: string;
}
