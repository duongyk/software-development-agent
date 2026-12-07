import { expect, test } from '@playwright/test';

declare const process: { env: Record<string, string | undefined> };

test('admin provisions a user who can sign in but cannot create users', async ({ page }) => {
  const adminEmail = process.env.E2E_ADMIN_EMAIL;
  const adminPassword = process.env.E2E_ADMIN_PASSWORD;
  test.skip(
    !adminEmail || !adminPassword,
    'Set E2E admin credentials to run this authenticated flow.',
  );

  const userEmail = `e2e-user-${Date.now()}-${test.info().workerIndex}@example.com`;
  const userPassword = 'e2e-user-password';

  await page.goto('/login');
  await page.getByLabel('Email').fill(adminEmail!);
  await page.getByLabel('Password').fill(adminPassword!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(
    page.getByRole('heading', { name: new RegExp(`Hello, ${adminEmail}`) }),
  ).toBeVisible();
  await expect(page.getByRole('link', { name: 'Create User' })).toBeVisible();

  await page.getByRole('link', { name: 'Create User' }).click();
  await page.getByLabel('Name').fill('E2E Standard User');
  await page.getByLabel('Email').fill(userEmail);
  await page.getByLabel('Initial password').fill(userPassword);
  await page.getByLabel('Confirm password').fill(userPassword);
  await page.getByLabel('Role').selectOption('USER');
  await page.getByRole('button', { name: 'Create User' }).click();
  await expect(page.getByRole('heading', { name: 'User created successfully' })).toBeVisible();

  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.getByLabel('Email').fill(userEmail);
  await page.getByLabel('Password').fill(userPassword);
  await page.getByRole('button', { name: 'Sign in' }).click();

  await expect(
    page.getByRole('heading', { name: new RegExp(`Hello, ${userEmail}`) }),
  ).toBeVisible();
  await expect(page.getByRole('link', { name: 'Create User' })).toHaveCount(0);
  await page.goto('/users/new');
  await expect(page).toHaveURL(/\/$/);
  await expect(
    page.getByRole('heading', { name: new RegExp(`Hello, ${userEmail}`) }),
  ).toBeVisible();

  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page).toHaveURL(/\/login$/);
});
