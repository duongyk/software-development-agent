import { flushPromises, mount } from '@vue/test-utils';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent, h } from 'vue';
import { createMemoryHistory, createRouter } from 'vue-router';
import type { LoginRequest } from '../../../src/models/auth';
import LoginView from '../../../src/views/auth/LoginView.vue';

const { signIn } = vi.hoisted(() => ({
  signIn: vi.fn<(request: LoginRequest) => Promise<void>>(),
}));

vi.mock('../../../src/stores/auth-store', () => ({
  useAuthStore: () => ({ signIn }),
}));

const Home = defineComponent({
  name: 'HomeTestView',
  setup: () => () => h('main', 'Hello'),
});

const router = createRouter({
  history: createMemoryHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    { path: '/', name: 'home', component: Home },
  ],
});

function httpError(status: number): Error {
  return Object.assign(new Error('Untrusted authentication diagnostic'), {
    isAxiosError: true as const,
    response: {
      status,
      data: {
        timestamp: '2026-12-04T10:00:00Z',
        status,
        code: 'INVALID_CREDENTIALS',
        message: 'Private backend detail',
        path: '/api/v1/auth/login',
      },
    },
  });
}

async function mountLogin(query: Record<string, string> = {}) {
  await router.push({ name: 'login', query });
  await router.isReady();
  return mount(LoginView, { global: { plugins: [router] } });
}

describe('LoginView', () => {
  beforeEach(async () => {
    signIn.mockReset();
    await router.push({ name: 'login' });
  });

  it('renders labeled fields and session-expired notice accessibly', async () => {
    const wrapper = await mountLogin({ reason: 'session-expired' });

    expect(wrapper.get('label[for="login-email"]').text()).toBe('Email');
    expect(wrapper.get('label[for="login-password"]').text()).toBe('Password');
    expect(wrapper.get('[role="status"]').text()).toContain('Your session expired.');
    expect(wrapper.get('input[type="password"]').attributes('autocomplete')).toBe(
      'current-password',
    );
  });

  it('shows required errors, focuses the first invalid field, and does not call authentication', async () => {
    await router.push({ name: 'login' });
    const wrapper = mount(LoginView, { attachTo: document.body, global: { plugins: [router] } });
    await wrapper.get('form').trigger('submit');

    expect(wrapper.get('#login-email-error').text()).toBe('Enter your email address.');
    expect(wrapper.get('#login-password-error').text()).toBe('Enter your password.');
    expect(wrapper.get('#login-email').attributes('aria-describedby')).toBe('login-email-error');
    expect(wrapper.get('#login-email').attributes('aria-invalid')).toBe('true');
    expect(document.activeElement).toBe(wrapper.get('#login-email').element);
    expect(signIn).not.toHaveBeenCalled();
    wrapper.unmount();
  });

  it('normalizes email, preserves password, and navigates to Hello on success', async () => {
    signIn.mockResolvedValue(undefined);
    const wrapper = await mountLogin();
    await wrapper.get('#login-email').setValue(' ADMIN@EXAMPLE.COM ');
    await wrapper.get('#login-password').setValue('  password  ');
    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(signIn).toHaveBeenCalledWith({ email: 'admin@example.com', password: '  password  ' });
    expect(router.currentRoute.value.name).toBe('home');
    expect((wrapper.get('#login-password').element as HTMLInputElement).value).toBe('');
  });

  it('uses a generic safe credential error and clears password after failure', async () => {
    signIn.mockRejectedValue(httpError(401));
    const wrapper = await mountLogin();
    await wrapper.get('#login-email').setValue('admin@example.com');
    await wrapper.get('#login-password').setValue('incorrect');
    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('[role="alert"]').text()).toBe('Email or password is incorrect.');
    expect(wrapper.text()).not.toContain('Private backend detail');
    expect((wrapper.get('#login-password').element as HTMLInputElement).value).toBe('');
  });

  it('disables submission and prevents duplicate login requests while pending', async () => {
    let resolveLogin: () => void = () => {};
    signIn.mockReturnValue(new Promise<void>((resolve) => (resolveLogin = resolve)));
    const wrapper = await mountLogin();
    await wrapper.get('#login-email').setValue('admin@example.com');
    await wrapper.get('#login-password').setValue('password');

    await wrapper.get('form').trigger('submit');
    await wrapper.get('form').trigger('submit');

    expect(wrapper.get('button[type="submit"]').attributes('disabled')).toBeDefined();
    expect(signIn).toHaveBeenCalledTimes(1);
    resolveLogin();
    await flushPromises();
  });
});
