<template>
  <main class="page-shell login-shell">
    <section class="page-card" aria-labelledby="login-title">
      <header class="page-header">
        <p class="eyebrow">Feature Demo</p>
        <h1 id="login-title">Sign in</h1>
        <p class="page-description">Use your account email and password to continue.</p>
      </header>

      <p v-if="sessionExpired" class="session-notice" role="status" aria-live="polite">
        Your session expired. Sign in again to continue.
      </p>

      <form class="user-form" novalidate @submit.prevent="submitForm">
        <div class="form-field">
          <label for="login-email">Email</label>
          <input
            id="login-email"
            ref="emailInput"
            v-model="email"
            name="email"
            type="email"
            autocomplete="username"
            inputmode="email"
            maxlength="254"
            required
            :aria-invalid="Boolean(fieldErrors.email)"
            :aria-describedby="fieldErrors.email ? 'login-email-error' : undefined"
            @input="clearFieldError('email')"
          />
          <p v-if="fieldErrors.email" id="login-email-error" class="field-error">
            {{ fieldErrors.email }}
          </p>
        </div>

        <div class="form-field">
          <label for="login-password">Password</label>
          <input
            id="login-password"
            ref="passwordInput"
            v-model="password"
            name="password"
            type="password"
            autocomplete="current-password"
            maxlength="72"
            required
            :aria-invalid="Boolean(fieldErrors.password)"
            :aria-describedby="fieldErrors.password ? 'login-password-error' : undefined"
            @input="clearFieldError('password')"
          />
          <p v-if="fieldErrors.password" id="login-password-error" class="field-error">
            {{ fieldErrors.password }}
          </p>
        </div>

        <p v-if="generalError" class="form-error" role="alert" aria-live="assertive">
          {{ generalError }}
        </p>

        <div class="form-actions">
          <button class="button button-primary" type="submit" :disabled="isSubmitting">
            {{ isSubmitting ? 'Signing in…' : 'Sign in' }}
          </button>
          <span v-if="isSubmitting" class="visually-hidden" role="status" aria-live="polite">
            Signing in. Please wait.
          </span>
        </div>
      </form>
    </section>
  </main>
</template>

<script setup lang="ts">
import { nextTick, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/auth-store';
import { classifyApiFailure } from '../../services/api-error';
import { validateLogin, type LoginErrors, type LoginField } from '../../validation/auth-validation';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const email = ref('');
const password = ref('');
const emailInput = ref<HTMLInputElement | null>(null);
const passwordInput = ref<HTMLInputElement | null>(null);
const fieldErrors = ref<LoginErrors>({});
const generalError = ref('');
const isSubmitting = ref(false);
const sessionExpired = route.query.reason === 'session-expired';

function clearFieldError(field: LoginField): void {
  delete fieldErrors.value[field];
  generalError.value = '';
}

async function focusFirstInvalidField(errors: LoginErrors): Promise<void> {
  await nextTick();
  if (errors.email) {
    emailInput.value?.focus();
  } else if (errors.password) {
    passwordInput.value?.focus();
  }
}

function showLoginFailure(error: unknown): void {
  const failure = classifyApiFailure(error);
  if (!failure) {
    generalError.value = 'Unable to sign in. Please try again.';
    return;
  }

  if (failure.kind === 'network') {
    generalError.value = 'Unable to connect to the server. Check your connection and try again.';
    return;
  }

  if (failure.status === 401) {
    generalError.value = 'Email or password is incorrect.';
    return;
  }

  if (failure.status === 400) {
    const mappedErrors: LoginErrors = {};
    for (const fieldError of failure.body?.fieldErrors ?? []) {
      if (fieldError.field === 'email' || fieldError.field === 'password') {
        mappedErrors[fieldError.field] ??= fieldError.message;
      }
    }
    fieldErrors.value = mappedErrors;
    if (Object.keys(mappedErrors).length > 0) {
      void focusFirstInvalidField(mappedErrors);
      return;
    }
  }

  generalError.value =
    failure.status >= 500
      ? 'The server could not sign you in. Please try again later.'
      : 'Unable to sign in. Please review your details and try again.';
}

async function submitForm(): Promise<void> {
  if (isSubmitting.value) {
    return;
  }

  fieldErrors.value = {};
  generalError.value = '';
  const validation = validateLogin({ email: email.value, password: password.value });
  fieldErrors.value = validation.errors;

  if (Object.keys(validation.errors).length > 0) {
    await focusFirstInvalidField(validation.errors);
    return;
  }

  isSubmitting.value = true;
  try {
    await authStore.signIn(validation.request);
    password.value = '';
    await router.replace({ name: 'home' });
  } catch (error: unknown) {
    password.value = '';
    showLoginFailure(error);
  } finally {
    isSubmitting.value = false;
  }
}
</script>
