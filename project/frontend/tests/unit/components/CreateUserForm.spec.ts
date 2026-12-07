import { flushPromises, mount, type VueWrapper } from '@vue/test-utils';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import CreateUserForm from '../../../src/components/users/CreateUserForm.vue';
import { createUser } from '../../../src/services/user-service';
import type { ApiErrorResponse } from '../../../src/models/api-error';
import type { UserResponse } from '../../../src/models/user';

vi.mock('../../../src/services/user-service', () => ({
  createUser: vi.fn(),
}));

const user: UserResponse = {
  id: '6019c20d-2b9f-45bf-a0f6-026e8666ef1f',
  name: 'Alex Example',
  email: 'alex@example.com',
  status: 'ACTIVE',
  role: 'USER',
  createdAt: '2026-12-03T10:00:00Z',
  updatedAt: '2026-12-03T10:00:00Z',
};
const adminUser: UserResponse = { ...user, role: 'ADMIN' };

function httpError(status: number, data: ApiErrorResponse): Error {
  return Object.assign(new Error('Untrusted server diagnostic'), {
    isAxiosError: true as const,
    response: { status, data },
  });
}

function apiError(
  status: number,
  fieldErrors: ApiErrorResponse['fieldErrors'] = [],
): ApiErrorResponse {
  return {
    timestamp: '2026-12-03T10:00:00Z',
    status,
    code: status === 409 ? 'EMAIL_ALREADY_EXISTS' : 'VALIDATION_ERROR',
    message: 'A safe API error message.',
    path: '/api/v1/users',
    fieldErrors,
  };
}

async function fillValidAccountFields(
  wrapper: VueWrapper,
  role: 'ADMIN' | 'USER' = 'USER',
): Promise<void> {
  await wrapper.get('#user-password').setValue('initial-password');
  await wrapper.get('#user-confirm-password').setValue('initial-password');
  await wrapper.get('#user-role').setValue(role);
}

describe('CreateUserForm', () => {
  beforeEach(() => {
    vi.mocked(createUser).mockReset();
  });

  it('renders labeled name and email fields and the expected controls', () => {
    const wrapper = mount(CreateUserForm);

    expect(wrapper.get('label[for="user-name"]').text()).toBe('Name');
    expect(wrapper.get('label[for="user-email"]').text()).toBe('Email');
    expect(wrapper.get('label[for="user-password"]').text()).toBe('Initial password');
    expect(wrapper.get('label[for="user-confirm-password"]').text()).toBe('Confirm password');
    expect(wrapper.get('label[for="user-role"]').text()).toBe('Role');
    expect(wrapper.get('#user-name').attributes('id')).toBe('user-name');
    expect(wrapper.get('#user-email').attributes('id')).toBe('user-email');
    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('');
    expect((wrapper.get('#user-email').element as HTMLInputElement).value).toBe('');
    expect((wrapper.get('#user-role').element as HTMLSelectElement).value).toBe('USER');
    expect(wrapper.get('button[type="submit"]').text()).toContain('Create User');
    expect(wrapper.get('button[type="button"]').text()).toBe('Reset');
    expect(wrapper.find('.field-error').exists()).toBe(false);
  });

  it('shows field-level validation, accessibility attributes, and focuses the first invalid field', async () => {
    const wrapper = mount(CreateUserForm, { attachTo: document.body });

    await wrapper.get('form').trigger('submit');

    expect(wrapper.get('#user-name-error').text()).toBe('Name is required.');
    expect(wrapper.get('#user-email-error').text()).toBe('Email is required.');
    expect(wrapper.get('#user-name').attributes('aria-invalid')).toBe('true');
    expect(wrapper.get('#user-name').attributes('aria-describedby')).toBe('user-name-error');
    expect(document.activeElement).toBe(wrapper.get('#user-name').element);
    expect(createUser).not.toHaveBeenCalled();
    wrapper.unmount();
  });

  it('submits normalized values and displays the public user result', async () => {
    vi.mocked(createUser).mockResolvedValue(adminUser);
    const wrapper = mount(CreateUserForm);

    await wrapper.get('#user-name').setValue('  Alex Example  ');
    await wrapper.get('#user-email').setValue(' ALEX@EXAMPLE.COM ');
    await fillValidAccountFields(wrapper, 'ADMIN');
    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(createUser).toHaveBeenCalledWith({
      name: 'Alex Example',
      email: 'alex@example.com',
      password: 'initial-password',
      role: 'ADMIN',
    });
    expect(wrapper.get('[role="status"]').text()).toContain(user.id);
    expect(wrapper.get('[role="status"]').text()).toContain('Alex Example');
    expect(wrapper.get('[role="status"]').text()).toContain('alex@example.com');
    expect(wrapper.get('[role="status"]').text()).toContain('ACTIVE');
    expect(wrapper.get('[role="status"]').text()).toContain('ADMIN');
    expect((wrapper.get('#user-password').element as HTMLInputElement).value).toBe('');
    expect(wrapper.text()).not.toContain('databaseId');
  });

  it('disables submission while creating and prevents duplicate requests', async () => {
    let resolveRequest: (createdUser: UserResponse) => void = () => {};
    vi.mocked(createUser).mockReturnValue(
      new Promise<UserResponse>((resolve) => {
        resolveRequest = resolve;
      }),
    );
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    expect(wrapper.get('button[type="submit"]').attributes('disabled')).toBeDefined();
    expect(wrapper.text()).toContain('Creating user. Please wait.');
    await wrapper.get('form').trigger('submit');
    expect(createUser).toHaveBeenCalledTimes(1);

    resolveRequest(user);
    await flushPromises();
    expect(wrapper.get('button[type="submit"]').attributes('disabled')).toBeUndefined();
  });

  it('maps HTTP 400 field errors and shows unmapped errors in the general area', async () => {
    vi.mocked(createUser).mockRejectedValue(
      httpError(
        400,
        apiError(400, [
          { field: 'name', message: 'Name was rejected.' },
          { field: 'email', message: 'Email was rejected.' },
          { field: 'serverField', message: 'A request field was rejected.' },
        ]),
      ),
    );
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('#user-name-error').text()).toBe('Name was rejected.');
    expect(wrapper.get('#user-email-error').text()).toBe('Email was rejected.');
    expect(wrapper.get('[role="alert"]').text()).toBe('A request field was rejected.');
    expect(wrapper.get('#user-name').attributes('aria-invalid')).toBe('true');
    expect(wrapper.get('#user-email').attributes('aria-invalid')).toBe('true');
    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('Alex Example');
    expect((wrapper.get('#user-email').element as HTMLInputElement).value).toBe('alex@example.com');
  });

  it('focuses the general error region when HTTP 400 has no known field errors', async () => {
    vi.mocked(createUser).mockRejectedValue(
      httpError(
        400,
        apiError(400, [{ field: 'serverField', message: 'A request field was rejected.' }]),
      ),
    );
    const wrapper = mount(CreateUserForm, { attachTo: document.body });
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('[role="alert"]').attributes('tabindex')).toBe('-1');
    expect(document.activeElement).toBe(wrapper.get('[role="alert"]').element);
    wrapper.unmount();
  });

  it('shows a field-level duplicate email message and preserves input values on HTTP 409', async () => {
    vi.mocked(createUser).mockRejectedValue(httpError(409, apiError(409)));
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('#user-email-error').text()).toBe('This email address is already in use.');
    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('Alex Example');
    expect((wrapper.get('#user-email').element as HTMLInputElement).value).toBe('alex@example.com');
  });

  it('shows a generic HTTP 500 error and never exposes exception details', async () => {
    vi.mocked(createUser).mockRejectedValue(
      Object.assign(httpError(500, apiError(500)), {
        stack: 'java.lang.IllegalStateException: private database details',
      }),
    );
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('[role="alert"]').text()).toBe(
      'The server could not create the user. Please try again later.',
    );
    expect(wrapper.text()).not.toContain('IllegalStateException');
    expect(wrapper.text()).not.toContain('private database details');
    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('Alex Example');
    expect((wrapper.get('#user-email').element as HTMLInputElement).value).toBe('alex@example.com');
  });

  it('uses a generic safe message for unexpected non-Axios errors', async () => {
    vi.mocked(createUser).mockRejectedValue(new Error('private unexpected diagnostic'));
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();

    expect(wrapper.get('[role="alert"]').text()).toBe(
      'Unable to create the user. Please try again.',
    );
    expect(wrapper.text()).not.toContain('private unexpected diagnostic');
  });

  it('shows a network error, preserves values, and allows a later retry', async () => {
    vi.mocked(createUser)
      .mockRejectedValueOnce(Object.assign(new Error('offline'), { isAxiosError: true as const }))
      .mockResolvedValueOnce(user);
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);

    await wrapper.get('form').trigger('submit');
    await flushPromises();
    expect(wrapper.get('[role="alert"]').text()).toContain('Unable to connect to the server.');
    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('Alex Example');

    await fillValidAccountFields(wrapper);
    await wrapper.get('form').trigger('submit');
    await flushPromises();
    expect(createUser).toHaveBeenCalledTimes(2);
    expect(wrapper.get('[role="status"]').text()).toContain(user.id);
    expect(wrapper.find('[role="alert"]').exists()).toBe(false);
  });

  it('clears entered values, messages, and the success result on reset without another request', async () => {
    vi.mocked(createUser).mockResolvedValue(user);
    const wrapper = mount(CreateUserForm);
    await wrapper.get('#user-name').setValue('Alex Example');
    await wrapper.get('#user-email').setValue('alex@example.com');
    await fillValidAccountFields(wrapper);
    await wrapper.get('form').trigger('submit');
    await flushPromises();
    expect(wrapper.find('[role="status"]').exists()).toBe(true);

    await wrapper.get('button[type="button"]').trigger('click');

    expect((wrapper.get('#user-name').element as HTMLInputElement).value).toBe('');
    expect((wrapper.get('#user-email').element as HTMLInputElement).value).toBe('');
    expect(wrapper.find('[role="status"]').exists()).toBe(false);
    expect(createUser).toHaveBeenCalledTimes(1);
  });

  it('clears validation errors on reset without calling the service', async () => {
    const wrapper = mount(CreateUserForm);
    await wrapper.get('form').trigger('submit');
    expect(wrapper.find('.field-error').exists()).toBe(true);

    await wrapper.get('button[type="button"]').trigger('click');

    expect(wrapper.find('.field-error').exists()).toBe(false);
    expect(createUser).not.toHaveBeenCalled();
  });
});
