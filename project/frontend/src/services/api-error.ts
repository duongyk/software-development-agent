import axios from 'axios';
import type { ApiErrorResponse } from '../models/api-error';

export type ApiFailure =
  { kind: 'network' } | { kind: 'http'; status: number; body?: ApiErrorResponse };

export function classifyApiFailure(error: unknown): ApiFailure | null {
  if (!axios.isAxiosError<ApiErrorResponse>(error)) {
    return null;
  }

  if (!error.response) {
    return { kind: 'network' };
  }

  return {
    kind: 'http',
    status: error.response.status,
    body: error.response.data,
  };
}
