<template>
  <form class="user-form" novalidate @submit.prevent="submitForm">
    <div class="form-field">
      <label for="user-name">Name</label>
      <input
        id="user-name"
        ref="nameInput"
        v-model="name"
        name="name"
        type="text"
        autocomplete="name"
        required
        :aria-invalid="Boolean(fieldErrors.name)"
        :aria-describedby="fieldErrors.name ? 'user-name-error' : undefined"
        @input="clearMessages('name')"
      />
      <p v-if="fieldErrors.name" id="user-name-error" class="field-error">
        {{ fieldErrors.name }}
      </p>
    </div>

    <div class="form-field">
      <label for="user-email">Email</label>
      <input
        id="user-email"
        ref="emailInput"
        v-model="email"
        name="email"
        type="email"
        autocomplete="email"
        required
        :aria-invalid="Boolean(fieldErrors.email)"
        :aria-describedby="fieldErrors.email ? 'user-email-error' : undefined"
        @input="clearMessages('email')"
      />
      <p v-if="fieldErrors.email" id="user-email-error" class="field-error">
        {{ fieldErrors.email }}
      </p>
    </div>

    <div class="form-field">
      <label for="user-password">Initial password</label>
      <input
        id="user-password"
        ref="passwordInput"
        v-model="password"
        name="password"
        type="password"
        autocomplete="new-password"
        minlength="8"
        maxlength="72"
        required
        :aria-invalid="Boolean(fieldErrors.password)"
        :aria-describedby="fieldErrors.password ? 'user-password-error' : 'user-password-hint'"
        @input="clearMessages('password')"
      />
      <p id="user-password-hint" class="page-description">Use 8–72 characters.</p>
      <p v-if="fieldErrors.password" id="user-password-error" class="field-error">
        {{ fieldErrors.password }}
      </p>
    </div>

    <div class="form-field">
      <label for="user-confirm-password">Confirm password</label>
      <input
        id="user-confirm-password"
        ref="confirmPasswordInput"
        v-model="confirmPassword"
        name="confirmPassword"
        type="password"
        autocomplete="new-password"
        required
        :aria-invalid="Boolean(fieldErrors.confirmPassword)"
        :aria-describedby="fieldErrors.confirmPassword ? 'user-confirm-password-error' : undefined"
        @input="clearMessages('confirmPassword')"
      />
      <p v-if="fieldErrors.confirmPassword" id="user-confirm-password-error" class="field-error">
        {{ fieldErrors.confirmPassword }}
      </p>
    </div>

    <div class="form-field">
      <label for="user-role">Role</label>
      <select
        id="user-role"
        v-model="role"
        name="role"
        required
        :aria-invalid="Boolean(fieldErrors.role)"
        :aria-describedby="fieldErrors.role ? 'user-role-error' : undefined"
        @change="clearMessages('role')"
      >
        <option value="USER">User</option>
        <option value="ADMIN">Admin</option>
      </select>
      <p v-if="fieldErrors.role" id="user-role-error" class="field-error">
        {{ fieldErrors.role }}
      </p>
    </div>

    <p
      v-if="generalError"
      ref="generalErrorElement"
      class="form-error"
      role="alert"
      aria-live="assertive"
      tabindex="-1"
    >
      {{ generalError }}
    </p>

    <div class="form-actions">
      <button class="button button-primary" type="submit" :disabled="isSubmitting">
        {{ isSubmitting ? 'Creating…' : 'Create User' }}
      </button>
      <button
        class="button button-secondary"
        type="button"
        :disabled="isSubmitting"
        @click="resetForm"
      >
        Reset
      </button>
      <span v-if="isSubmitting" class="visually-hidden" role="status" aria-live="polite">
        Creating user. Please wait.
      </span>
    </div>

    <section
      v-if="createdUser"
      class="result-card"
      aria-labelledby="success-title"
      role="status"
      aria-live="polite"
    >
      <h2 id="success-title">User created successfully</h2>
      <p>The user was saved and is ready to use.</p>
      <dl class="user-details">
        <div>
          <dt>UUID</dt>
          <dd>{{ createdUser.id }}</dd>
        </div>
        <div>
          <dt>Name</dt>
          <dd>{{ createdUser.name }}</dd>
        </div>
        <div>
          <dt>Email</dt>
          <dd>{{ createdUser.email }}</dd>
        </div>
        <div>
          <dt>Status</dt>
          <dd>{{ createdUser.status }}</dd>
        </div>
        <div>
          <dt>Role</dt>
          <dd>{{ createdUser.role }}</dd>
        </div>
      </dl>
    </section>
  </form>
</template>

<script setup lang="ts">
import { nextTick, ref } from 'vue';
import type { UserResponse } from '../../models/user';
import { classifyApiFailure } from '../../services/api-error';
import { createUser } from '../../services/user-service';
import type { AuthRole } from '../../models/auth';
import { validateCreateUser, type CreateUserValues } from '../../validation/user-validation';

type UserField = keyof CreateUserValues;
type FieldErrors = Partial<Record<UserField, string>>;

interface FocusTarget {
  focus: () => void;
}

const name = ref('');
const email = ref('');
const password = ref('');
const confirmPassword = ref('');
const role = ref<AuthRole>('USER');
const nameInput = ref<HTMLInputElement | null>(null);
const emailInput = ref<HTMLInputElement | null>(null);
const passwordInput = ref<HTMLInputElement | null>(null);
const confirmPasswordInput = ref<HTMLInputElement | null>(null);
const generalErrorElement = ref<FocusTarget | null>(null);
const fieldErrors = ref<FieldErrors>({});
const generalError = ref('');
const isSubmitting = ref(false);
const createdUser = ref<UserResponse | null>(null);

function clearMessages(field?: UserField): void {
  if (field) {
    delete fieldErrors.value[field];
  } else {
    fieldErrors.value = {};
  }

  generalError.value = '';
  createdUser.value = null;
}

async function focusFirstInvalidField(errors: FieldErrors): Promise<void> {
  await nextTick();
  if (errors.name) {
    nameInput.value?.focus();
  } else if (errors.email) {
    emailInput.value?.focus();
  } else if (errors.password) {
    passwordInput.value?.focus();
  } else if (errors.confirmPassword) {
    confirmPasswordInput.value?.focus();
  }
}

async function focusGeneralError(): Promise<void> {
  await nextTick();
  generalErrorElement.value?.focus();
}

function applyApiErrors(error: unknown): void {
  const failure = classifyApiFailure(error);
  if (!failure) {
    generalError.value = 'Unable to create the user. Please try again.';
    return;
  }

  if (failure.kind === 'network') {
    generalError.value = 'Unable to connect to the server. Check your connection and try again.';
    return;
  }

  const { status, body } = failure;
  if (status === 400) {
    const mappedErrors: FieldErrors = {};
    const unmatchedErrors: string[] = [];

    for (const fieldError of body?.fieldErrors ?? []) {
      if (
        fieldError.field === 'name' ||
        fieldError.field === 'email' ||
        fieldError.field === 'password' ||
        fieldError.field === 'role'
      ) {
        mappedErrors[fieldError.field] ??= fieldError.message;
      } else {
        unmatchedErrors.push(fieldError.message);
      }
    }

    fieldErrors.value = mappedErrors;
    generalError.value =
      unmatchedErrors[0] ??
      (Object.keys(mappedErrors).length === 0
        ? body?.message || 'The submitted information is invalid. Review the form and try again.'
        : '');
    if (Object.keys(mappedErrors).length > 0) {
      void focusFirstInvalidField(mappedErrors);
    } else {
      void focusGeneralError();
    }
    return;
  }

  if (status === 409) {
    fieldErrors.value = { email: 'This email address is already in use.' };
    void focusFirstInvalidField(fieldErrors.value);
    return;
  }

  if (status >= 500) {
    generalError.value = 'The server could not create the user. Please try again later.';
    return;
  }

  generalError.value = 'Unable to create the user. Please review the form and try again.';
}

async function submitForm(): Promise<void> {
  if (isSubmitting.value) {
    return;
  }

  clearMessages();
  const validation = validateCreateUser({
    name: name.value,
    email: email.value,
    password: password.value,
    confirmPassword: confirmPassword.value,
    role: role.value,
  });
  fieldErrors.value = validation.errors;

  if (Object.keys(validation.errors).length > 0) {
    await focusFirstInvalidField(validation.errors);
    return;
  }

  isSubmitting.value = true;
  try {
    createdUser.value = await createUser(validation.request);
  } catch (error: unknown) {
    applyApiErrors(error);
  } finally {
    password.value = '';
    confirmPassword.value = '';
    isSubmitting.value = false;
  }
}

function resetForm(): void {
  if (isSubmitting.value) {
    return;
  }

  name.value = '';
  email.value = '';
  password.value = '';
  confirmPassword.value = '';
  role.value = 'USER';
  clearMessages();
}
</script>
