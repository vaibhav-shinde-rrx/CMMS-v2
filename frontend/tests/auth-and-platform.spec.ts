import { test, expect } from '@playwright/test';

const LOGIN_EMAIL = process.env.E2E_LOGIN_EMAIL || 'vaibhavshinderrx@gmail.com';
const LOGIN_PASSWORD = process.env.E2E_LOGIN_PASSWORD || 'SystemPass1!';

test.describe('Login and platform', () => {
  test('unauthenticated user is redirected to login from /', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveURL(/\/login/);
  });

  test('login with valid credentials redirects to /platform', async ({ page }) => {
    await page.goto('/login');
    await page.getByPlaceholder('Email').fill(LOGIN_EMAIL);
    await page.getByPlaceholder('Password').fill(LOGIN_PASSWORD);
    await page.getByRole('button', { name: 'Sign In' }).click();
    await expect(page).toHaveURL(/\/platform/);
  });

  test('platform hub shows User Management card for admin', async ({ page }) => {
    await page.goto('/login');
    await page.getByPlaceholder('Email').fill(LOGIN_EMAIL);
    await page.getByPlaceholder('Password').fill(LOGIN_PASSWORD);
    await page.getByRole('button', { name: 'Sign In' }).click();
    await expect(page).toHaveURL(/\/platform/);
    await expect(page.getByText('User Management')).toBeVisible();
    await expect(page.getByRole('link', { name: 'Manage' }).or(page.getByText('Manage'))).toBeVisible();
  });

  test('admin can navigate to User Management dashboard', async ({ page }) => {
    await page.goto('/login');
    await page.getByPlaceholder('Email').fill(LOGIN_EMAIL);
    await page.getByPlaceholder('Password').fill(LOGIN_PASSWORD);
    await page.getByRole('button', { name: 'Sign In' }).click();
    await expect(page).toHaveURL(/\/platform/);
    await page.getByRole('link', { name: 'Manage' }).first().click();
    await expect(page).toHaveURL(/\/usermanagement\/dashboard/);
    await expect(page.getByText('Dashboard')).toBeVisible();
  });

  test('tenant list page loads', async ({ page }) => {
    await page.goto('/login');
    await page.getByPlaceholder('Email').fill(LOGIN_EMAIL);
    await page.getByPlaceholder('Password').fill(LOGIN_PASSWORD);
    await page.getByRole('button', { name: 'Sign In' }).click();
    await page.goto('/usermanagement/tenants');
    await expect(page.getByText('Tenants')).toBeVisible();
  });
});
