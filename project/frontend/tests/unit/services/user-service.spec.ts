import { beforeEach, describe, expect, it, vi } from 'vitest';
import { apiClient } from '../../../src/services/api-client';
import { createUser } from '../../../src/services/user-service';
import type { CreateUserRequest, UserResponse } from '../../../src/models/user';

vi.mock('../../../src/services/api-client', () => ({
  apiClient: {
    post: vi.fn(),
  },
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

describe('createUser service', () => {
  beforeEach(() => {
    vi.mocked(apiClient.post).mockReset();
  });

  it('posts the typed request to the relative users endpoint and returns the response data', async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: user } as Awaited<
      ReturnType<typeof apiClient.post<UserResponse>>
    >);
    const request: CreateUserRequest = {
      name: 'Alex Example',
      email: 'alex@example.com',
      password: 'initial-password',
      role: 'USER',
    };

    await expect(createUser(request)).resolves.toEqual(user);
    expect(apiClient.post).toHaveBeenCalledWith('/users', request);
  });

  it('propagates HTTP errors for the caller to handle', async () => {
    const error = new Error('HTTP request failed');
    vi.mocked(apiClient.post).mockRejectedValue(error);

    await expect(
      createUser({
        name: 'Alex Example',
        email: 'alex@example.com',
        password: 'initial-password',
        role: 'USER',
      }),
    ).rejects.toBe(error);
  });
});
