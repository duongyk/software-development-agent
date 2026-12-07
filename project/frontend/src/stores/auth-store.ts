import { defineStore } from 'pinia';
import { ref } from 'vue';
import type { AuthenticatedUser, LoginRequest } from '../models/auth';
import { classifyApiFailure } from '../services/api-error';
import { getCurrentUser, login, logout } from '../services/auth-service';
import { setCsrfToken } from '../services/api-client';

export const useAuthStore = defineStore('auth', () => {
  const user = ref<AuthenticatedUser | null>(null);
  const isRestoring = ref(false);
  const isInitialized = ref(false);
  const restoreError = ref('');
  let restoreTask: Promise<void> | null = null;

  async function restoreSession(): Promise<void> {
    if (isInitialized.value) {
      return;
    }
    if (restoreTask) {
      return restoreTask;
    }

    isRestoring.value = true;
    restoreTask = (async () => {
      try {
        user.value = await getCurrentUser();
        restoreError.value = '';
      } catch (error: unknown) {
        user.value = null;
        const failure = classifyApiFailure(error);
        restoreError.value =
          failure?.kind === 'http' && failure.status === 401
            ? ''
            : 'Unable to verify your session. Sign in to continue.';
      } finally {
        isInitialized.value = true;
        isRestoring.value = false;
        restoreTask = null;
      }
    })();
    return restoreTask;
  }

  async function signIn(credentials: LoginRequest): Promise<void> {
    restoreError.value = '';
    user.value = await login(credentials);
    isInitialized.value = true;
  }

  async function signOut(): Promise<void> {
    await logout();
    clearSession();
  }

  function clearSession(): void {
    user.value = null;
    isInitialized.value = true;
    restoreError.value = '';
    setCsrfToken(null);
  }

  return {
    user,
    isRestoring,
    isInitialized,
    restoreError,
    restoreSession,
    signIn,
    signOut,
    clearSession,
  };
});
