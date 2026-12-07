import type { LoginRequest } from '../models/auth';

export interface LoginValues {
  email: string;
  password: string;
}

export type LoginField = keyof LoginValues;

export type LoginErrors = Partial<Record<LoginField, string>>;

export interface LoginValidationResult {
  request: LoginRequest;
  errors: LoginErrors;
}

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validateLogin(values: LoginValues): LoginValidationResult {
  const email = values.email.trim().toLowerCase();
  const errors: LoginErrors = {};

  if (!email) {
    errors.email = 'Enter your email address.';
  } else if (email.length > 254 || !emailPattern.test(email)) {
    errors.email = 'Enter a valid email address.';
  }

  if (!values.password) {
    errors.password = 'Enter your password.';
  } else if (values.password.length > 72 || new TextEncoder().encode(values.password).length > 72) {
    errors.password = 'Password must be no more than 72 UTF-8 bytes.';
  }

  return {
    request: { email, password: values.password },
    errors,
  };
}
