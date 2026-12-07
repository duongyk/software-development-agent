export type AuthRole = 'ADMIN' | 'USER';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AuthenticatedUser {
  email: string;
  role: AuthRole;
}

export interface CsrfTokenResponse {
  token: string;
  headerName: string;
}
