import { expect, test } from '@playwright/test';

declare const process: { env: Record<string, string | undefined> };

test('creates a user through the frontend and backend API', async ({ page }) => {
  const adminEmail = process.env.E2E_ADMIN_EMAIL;
  const adminPassword = process.env.E2E_ADMIN_PASSWORD;
  test.skip(
    !adminEmail || !adminPassword,
    'Set E2E admin credentials to run this authenticated flow.',
  );

  const email = `e2e-${Date.now()}-${test.info().workerIndex}@example.com`;

  await page.goto('/login');
  await page.getByLabel('Email').fill(adminEmail!);
  await page.getByLabel('Password').fill(adminPassword!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(
    page.getByRole('heading', { name: new RegExp(`Hello, ${adminEmail}`) }),
  ).toBeVisible();

  await page.getByRole('link', { name: 'Create User' }).click();
  await expect(page.getByRole('heading', { name: 'Create User' })).toBeVisible();
  await page.getByLabel('Name').fill('E2E Example User');
  await page.getByLabel('Email').fill(email.toUpperCase());
  await page.getByLabel('Initial password').fill('e2e-initial-password');
  await page.getByLabel('Confirm password').fill('e2e-initial-password');
  await page.getByLabel('Role').selectOption('USER');
  await page.getByRole('button', { name: 'Create User' }).click();

  const result = page.getByRole('heading', { name: 'User created successfully' });
  await expect(result).toBeVisible();
  await expect(page.getByText(email, { exact: true })).toBeVisible();
  await expect(page.getByText('E2E Example User', { exact: true })).toBeVisible();
  await expect(page.getByText('ACTIVE', { exact: true })).toBeVisible();
  await expect(page.getByText('USER', { exact: true })).toBeVisible();

  const resultSection = page.locator('.result-card');
  await expect(resultSection.locator('dd').first()).toHaveText(
    /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i,
  );
});
