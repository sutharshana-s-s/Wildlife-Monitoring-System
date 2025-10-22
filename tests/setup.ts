import { test as base } from '@playwright/test';
import { LoginPage } from './page-objects/login-page';
import { DashboardPage } from './page-objects/dashboard-page';
import { TestHelpers } from './utils/test-helpers';

// Extend basic test by providing page objects
export const test = base.extend<{
  loginPage: LoginPage;
  dashboardPage: DashboardPage;
  testHelpers: typeof TestHelpers;
}>({
  loginPage: async ({ page }, use) => {
    const loginPage = new LoginPage(page);
    await use(loginPage);
  },
  
  dashboardPage: async ({ page }, use) => {
    const dashboardPage = new DashboardPage(page);
    await use(dashboardPage);
  },
  
  testHelpers: async ({}, use) => {
    await use(TestHelpers);
  }
});

export { expect } from '@playwright/test';
