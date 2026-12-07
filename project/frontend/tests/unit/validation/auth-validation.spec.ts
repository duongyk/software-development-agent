import { describe, expect, it } from 'vitest';
import { validateLogin } from '../../../src/validation/auth-validation';

describe('validateLogin', () => {
  it('requires an email and password', () => {
    expect(validateLogin({ email: ' ', password: '' }).errors).toEqual({
      email: 'Enter your email address.',
      password: 'Enter your password.',
    });
  });

  it('rejects malformed or oversized email addresses', () => {
    expect(validateLogin({ email: 'not-an-email', password: 'password' }).errors.email).toBe(
      'Enter a valid email address.',
    );
    expect(
      validateLogin({ email: `${'a'.repeat(245)}@example.com`, password: 'password' }).errors.email,
    ).toBe('Enter a valid email address.');
  });

  it('normalizes email without trimming the password', () => {
    expect(validateLogin({ email: ' ADMIN@Example.COM ', password: '  password  ' })).toEqual({
      request: { email: 'admin@example.com', password: '  password  ' },
      errors: {},
    });
  });

  it('rejects login passwords over BCrypt UTF-8 byte limit', () => {
    const longPassword = 'é'.repeat(37);
    expect(
      validateLogin({ email: 'person@example.com', password: longPassword }).errors.password,
    ).toBe('Password must be no more than 72 UTF-8 bytes.');
  });
});
