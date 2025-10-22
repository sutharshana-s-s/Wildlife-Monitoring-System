import { test, expect } from '@playwright/test';
import { LoginPage } from './page-objects/login-page';
import { DashboardPage } from './page-objects/dashboard-page';
import { TestHelpers } from './utils/test-helpers';

test.describe('Example Test Suite', () => {
  test('should demonstrate basic test functionality', async ({ page }) => {
    const loginPage = new LoginPage(page);
    
    // Navigate to the application
    await loginPage.goto();
    await loginPage.waitForPageLoad();
    
    // Verify page elements are visible
    await expect(loginPage.title).toBeVisible();
    await expect(loginPage.googleLoginButton).toBeVisible();
    
    // Take a screenshot for documentation
    await TestHelpers.takeScreenshot(page, 'login-page-loaded');
    
    // Verify page title
    await TestHelpers.verifyPageTitle(page, 'Wildlife Monitoring System');
  });

  test('should handle authentication flow', async ({ page }) => {
    const loginPage = new LoginPage(page);
    const dashboardPage = new DashboardPage(page);
    
    // Mock authentication
    await TestHelpers.mockAuthentication(page, 'ranger');
    
    // Navigate to dashboard
    await dashboardPage.goto();
    await dashboardPage.waitForPageLoad();
    
    // Verify dashboard elements
    await dashboardPage.verifyDashboardElements();
    
    // Test search functionality
    await dashboardPage.searchForLocation('Bandipur');
    
    // Verify search was performed
    await expect(dashboardPage.searchInput).toHaveValue('Bandipur');
  });

  test('should be responsive on different screen sizes', async ({ page }) => {
    const loginPage = new LoginPage(page);
    
    // Test desktop view
    await page.setViewportSize({ width: 1920, height: 1080 });
    await loginPage.goto();
    await loginPage.waitForPageLoad();
    await loginPage.verifyLoginPageElements();
    
    // Test tablet view
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.reload();
    await loginPage.waitForPageLoad();
    await loginPage.verifyLoginPageElements();
    
    // Test mobile view
    await page.setViewportSize({ width: 375, height: 667 });
    await page.reload();
    await loginPage.waitForPageLoad();
    await loginPage.verifyLoginPageElements();
  });
});
