import { beforeEach, describe, expect, it, vi } from 'vitest';

const { authStore, setSessionExpiredHandler } = vi.hoisted(() => ({
  authStore: {
    user: null as { email: string; role: 'ADMIN' | 'USER' } | null,
    restoreSession: vi.fn<() => Promise<void>>(),
    clearSession: vi.fn(),
  },
  setSessionExpiredHandler: vi.fn(),
}));

vi.mock('../../../src/stores/auth-store', () => ({
  useAuthStore: () => authStore,
}));

vi.mock('../../../src/services/api-client', () => ({
  setSessionExpiredHandler,
}));

import router from '../../../src/router';

describe('authenticated route guard', () => {
  beforeEach(async () => {
    authStore.user = null;
    authStore.restoreSession.mockReset().mockResolvedValue(undefined);
    await router.push({ name: 'login' });
  });

  it('redirects anonymous visitors away from protected pages', async () => {
    await router.push({ name: 'home' });

    expect(authStore.restoreSession).toHaveBeenCalledOnce();
    expect(router.currentRoute.value.name).toBe('login');
  });

  it('allows USER to Hello but redirects USER away from Create User', async () => {
    authStore.user = { email: 'user@example.com', role: 'USER' };

    await router.push({ name: 'home' });
    expect(router.currentRoute.value.name).toBe('home');

    await router.push({ name: 'create-user' });
    expect(router.currentRoute.value.name).toBe('home');
  });

  it('allows ADMIN to access Create User', async () => {
    authStore.user = { email: 'admin@example.com', role: 'ADMIN' };

    await router.push({ name: 'create-user' });

    expect(router.currentRoute.value.name).toBe('create-user');
  });
});
