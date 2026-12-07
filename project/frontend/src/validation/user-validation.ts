import type { CreateUserRequest } from '../models/user';
import type { AuthRole } from '../models/auth';

export interface CreateUserValues {
  name: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: AuthRole;
}

export interface CreateUserValidationResult {
  request: CreateUserRequest;
  errors: Partial<Record<keyof CreateUserValues, string>>;
}

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validateCreateUser(values: CreateUserValues): CreateUserValidationResult {
  const name = values.name.trim();
  const email = values.email.trim().toLowerCase();
  const errors: Partial<Record<keyof CreateUserValues, string>> = {};
  const passwordCharacters = values.password.length;
  const passwordBytes = new TextEncoder().encode(values.password).length;

  if (!name) {
    errors.name = 'Name is required.';
  } else if (name.length > 100) {
    errors.name = 'Name must be 100 characters or fewer.';
  }

  if (!email) {
    errors.email = 'Email is required.';
  } else if (!emailPattern.test(email)) {
    errors.email = 'Enter a valid email address.';
  }

  if (!values.password) {
    errors.password = 'Password is required.';
  } else if (passwordCharacters < 8 || passwordCharacters > 72) {
    errors.password = 'Password must be between 8 and 72 characters.';
  } else if (passwordBytes > 72) {
    errors.password = 'Password must be no more than 72 UTF-8 bytes.';
  }

  if (values.password && values.confirmPassword !== values.password) {
    errors.confirmPassword = 'Passwords do not match.';
  }

  if (values.role !== 'ADMIN' && values.role !== 'USER') {
    errors.role = 'Choose a supported role.';
  }

  return {
    request: { name, email, password: values.password, role: values.role },
    errors,
  };
}
