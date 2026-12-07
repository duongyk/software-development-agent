<template>
  <main class="page-shell">
    <div class="page-card authenticated-shell">
      <header class="app-header">
        <RouterLink class="app-brand" :to="{ name: 'home' }">Feature Demo</RouterLink>
        <nav class="app-navigation" aria-label="Main navigation">
          <RouterLink :to="{ name: 'home' }">Hello</RouterLink>
          <RouterLink v-if="authStore.user?.role === 'ADMIN'" :to="{ name: 'create-user' }">
            Create User
          </RouterLink>
          <button
            class="button button-secondary"
            type="button"
            :disabled="isLoggingOut"
            @click="signOut"
          >
            {{ isLoggingOut ? 'Signing out…' : 'Sign out' }}
          </button>
        </nav>
      </header>

      <p v-if="logoutError" class="form-error" role="alert" aria-live="assertive">
        {{ logoutError }}
      </p>
      <span v-if="isLoggingOut" class="visually-hidden" role="status" aria-live="polite">
        Signing out. Please wait.
      </span>

      <RouterView />
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth-store';

const authStore = useAuthStore();
const router = useRouter();
const isLoggingOut = ref(false);
const logoutError = ref('');

async function signOut(): Promise<void> {
  if (isLoggingOut.value) {
    return;
  }

  logoutError.value = '';
  isLoggingOut.value = true;
  try {
    await authStore.signOut();
    await router.replace({ name: 'login' });
  } catch {
    logoutError.value = 'Unable to sign out. Please try again.';
  } finally {
    isLoggingOut.value = false;
  }
}
</script>
