import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { AuthenticatedUser, CsrfTokenResponse } from '../../../src/models/auth';
import { login, logout } from '../../../src/services/auth-service';

const { get, post, setCsrfToken } = vi.hoisted(() => ({
  get: vi.fn(),
  post: vi.fn(),
  setCsrfToken: vi.fn(),
}));

vi.mock('../../../src/services/api-client', () => ({
  apiClient: { get, post },
  setCsrfToken,
}));

const csrf: CsrfTokenResponse = { token: 'csrf-token', headerName: 'X-CSRF-TOKEN' };
const admin: AuthenticatedUser = { email: 'admin@example.com', role: 'ADMIN' };

describe('auth-service', () => {
  beforeEach(() => {
    get.mockReset();
    post.mockReset();
    setCsrfToken.mockReset();
  });

  it('gets CSRF before and after login and returns only the authenticated identity', async () => {
    get.mockResolvedValue({ data: csrf });
    post.mockResolvedValue({ data: admin });

    await expect(login({ email: admin.email, password: 'secret' })).resolves.toEqual(admin);

    expect(get).toHaveBeenNthCalledWith(1, '/auth/csrf');
    expect(post).toHaveBeenCalledWith('/auth/login', { email: admin.email, password: 'secret' });
    expect(get).toHaveBeenNthCalledWith(2, '/auth/csrf');
    expect(setCsrfToken).toHaveBeenCalledTimes(2);
  });

  it('refreshes CSRF before logout and clears the in-memory token', async () => {
    get.mockResolvedValue({ data: csrf });
    post.mockResolvedValue({ status: 204 });

    await logout();

    expect(get).toHaveBeenCalledWith('/auth/csrf');
    expect(post).toHaveBeenCalledWith('/auth/logout');
    expect(setCsrfToken).toHaveBeenLastCalledWith(null);
  });
});
