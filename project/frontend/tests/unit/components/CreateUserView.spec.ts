import { mount } from '@vue/test-utils';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import CreateUserForm from '../../../src/components/users/CreateUserForm.vue';
import router from '../../../src/router';
import CreateUserView from '../../../src/views/users/CreateUserView.vue';

const { authStore } = vi.hoisted(() => ({
  authStore: {
    user: { email: 'admin@example.com', role: 'ADMIN' as const },
    restoreSession: vi.fn<() => Promise<void>>(),
    clearSession: vi.fn(),
  },
}));

vi.mock('../../../src/stores/auth-store', () => ({
  useAuthStore: () => authStore,
}));

describe('CreateUserView', () => {
  beforeEach(() => {
    authStore.restoreSession.mockReset().mockResolvedValue(undefined);
  });

  it('renders the page heading and create-user form', () => {
    const wrapper = mount(CreateUserView);

    expect(wrapper.get('h1').text()).toBe('Create User');
    expect(wrapper.findComponent(CreateUserForm).exists()).toBe(true);
  });

  it('resolves the screen at /users/new', async () => {
    await router.push('/users/new');

    expect(router.currentRoute.value.path).toBe('/users/new');
    expect(router.currentRoute.value.name).toBe('create-user');
  });
});
