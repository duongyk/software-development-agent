import axios from 'axios';
import type { CsrfTokenResponse } from '../models/auth';

const fallbackApiBaseUrl = 'http://localhost:8080/api/v1';
const configuredApiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim();

export const apiClient = axios.create({
  baseURL: configuredApiBaseUrl || fallbackApiBaseUrl,
  timeout: 10_000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

let csrfToken: CsrfTokenResponse | null = null;
let sessionExpiredHandler: (() => void) | null = null;

export function setCsrfToken(token: CsrfTokenResponse | null): void {
  csrfToken = token;
}

export function setSessionExpiredHandler(handler: (() => void) | null): void {
  sessionExpiredHandler = handler;
}

apiClient.interceptors.request.use((config) => {
  const method = config.method?.toLowerCase();
  if (csrfToken && method && !['get', 'head', 'options', 'trace'].includes(method)) {
    config.headers.set(csrfToken.headerName, csrfToken.token);
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (axios.isAxiosError(error) && error.response?.status === 401) {
      const requestUrl = error.config?.url ?? '';
      if (!requestUrl.endsWith('/auth/login') && !requestUrl.endsWith('/auth/me')) {
        sessionExpiredHandler?.();
      }
    }
    return Promise.reject(error);
  },
);
