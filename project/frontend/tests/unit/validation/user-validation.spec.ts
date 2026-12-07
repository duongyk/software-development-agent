import { describe, expect, it } from 'vitest';
import { validateCreateUser, type CreateUserValues } from '../../../src/validation/user-validation';

const validValues: CreateUserValues = {
  name: 'Person',
  email: 'person@example.com',
  password: 'initial-password',
  confirmPassword: 'initial-password',
  role: 'USER',
};

function validate(values: Partial<CreateUserValues> = {}) {
  return validateCreateUser({ ...validValues, ...values });
}

describe('validateCreateUser', () => {
  it('requires a name and trims whitespace before validation', () => {
    expect(validate({ name: '' }).errors.name).toBe('Name is required.');
    expect(validate({ name: '   ' }).errors.name).toBe('Name is required.');
  });

  it('accepts trimmed names at the 1 and 100 character boundaries', () => {
    expect(validate({ name: ' A ' }).errors.name).toBeUndefined();
    expect(validate({ name: ` ${'a'.repeat(100)} ` }).errors.name).toBeUndefined();
  });

  it('rejects a name longer than 100 characters after trimming', () => {
    expect(validate({ name: 'a'.repeat(101) }).errors.name).toBe(
      'Name must be 100 characters or fewer.',
    );
  });

  it('requires an email address', () => {
    expect(validate({ email: '   ' }).errors.email).toBe('Email is required.');
  });

  it('rejects malformed email addresses', () => {
    expect(validate({ email: 'not-an-email' }).errors.email).toBe('Enter a valid email address.');
  });

  it('trims and lowercases a valid email address for the API request', () => {
    expect(validate({ name: ' Person ', email: ' PERSON@Example.COM ', role: 'ADMIN' })).toEqual({
      request: {
        name: 'Person',
        email: 'person@example.com',
        password: 'initial-password',
        role: 'ADMIN',
      },
      errors: {},
    });
  });

  it('requires passwords of 8 to 72 characters and an exact confirmation', () => {
    expect(validate({ password: '', confirmPassword: '' }).errors.password).toBe(
      'Password is required.',
    );
    expect(validate({ password: 'short', confirmPassword: 'short' }).errors.password).toContain(
      '8 and 72',
    );
    expect(
      validate({ password: 'valid-password', confirmPassword: 'different' }).errors.confirmPassword,
    ).toBe('Passwords do not match.');
    expect(
      validate({ password: 'p'.repeat(73), confirmPassword: 'p'.repeat(73) }).errors.password,
    ).toContain('8 and 72');
  });

  it('rejects passwords over BCrypt UTF-8 byte limit without trimming them', () => {
    const multibytePassword = 'é'.repeat(37);
    expect(
      validate({ password: multibytePassword, confirmPassword: multibytePassword }).errors.password,
    ).toBe('Password must be no more than 72 UTF-8 bytes.');
    expect(
      validate({ password: '  password  ', confirmPassword: '  password  ' }).request.password,
    ).toBe('  password  ');
  });
});
