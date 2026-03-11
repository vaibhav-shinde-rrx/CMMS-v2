import { defineConfig, devices } from '@playwright/test';

/**
 * E2E tests run against a running frontend (and backend). Start stack with:
 *   docker compose up -d
 * Then: npx playwright test
 * Or against local dev: BASE_URL=http://localhost:5173 npx playwright test
 */
export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: 1,
  reporter: 'html',
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:8081',
    trace: 'on-first-retry',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  ],
});
