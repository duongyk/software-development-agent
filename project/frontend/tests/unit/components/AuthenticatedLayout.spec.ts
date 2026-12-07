import { flushPromises, mount } from '@vue/test-utils';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent, h } from 'vue';
import { createMemoryHistory, createRouter } from 'vue-router';
import AuthenticatedLayout from '../../../src/layouts/AuthenticatedLayout.vue';

const { authStore } = vi.hoisted(() => ({
  authStore: {
    user: null as { email: string; role: 'ADMIN' | 'USER' } | null,
    signOut: vi.fn<() => Promise<void>>(),
  },
}));

vi.mock('../../../src/stores/auth-store', () => ({
  useAuthStore: () => authStore,
}));

const ChildView = defineComponent({
  name: 'ChildTestView',
  setup: () => () => h('main', 'Child'),
});

const router = createRouter({
  history: createMemoryHistory(),
  routes: [
    { path: '/', name: 'home', component: ChildView },
    { path: '/users/new', name: 'create-user', component: ChildView },
    { path: '/login', name: 'login', component: ChildView },
  ],
});

async function mountLayout(role: 'ADMIN' | 'USER') {
  authStore.user = { email: 'person@example.com', role };
  await router.push({ name: 'home' });
  await router.isReady();
  return mount(AuthenticatedLayout, { global: { plugins: [router] } });
}

describe('AuthenticatedLayout', () => {
  beforeEach(() => {
    authStore.signOut.mockReset().mockResolvedValue(undefined);
  });

  it('shows the Create User link only to ADMIN', async () => {
    const adminView = await mountLayout('ADMIN');
    expect(adminView.find('a[href="/users/new"]').exists()).toBe(true);
    adminView.unmount();

    const userView = await mountLayout('USER');
    expect(userView.find('a[href="/users/new"]').exists()).toBe(false);
  });

  it('invalidates the session and navigates to login on sign out', async () => {
    const wrapper = await mountLayout('USER');
    await wrapper.get('button').trigger('click');
    await flushPromises();

    expect(authStore.signOut).toHaveBeenCalledOnce();
    expect(router.currentRoute.value.name).toBe('login');
  });
});
