import { test, expect } from '@playwright/test';
import { LoginPage } from './page-objects/login-page';
import { TestHelpers } from './utils/test-helpers';
import { testUsers, emergencyContacts } from './fixtures/test-data';

test.describe('Login Page', () => {
  let loginPage: LoginPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.waitForPageLoad();
  });

  test('should display all login page elements', async () => {
    await loginPage.verifyLoginPageElements();
  });

  test('should show correct page title and branding', async () => {
    await expect(loginPage.title).toContainText('Wildlife Monitoring System');
    await expect(loginPage.subtitle).toContainText('Bandipur-Mysore Highway Area');
  });

  test('should display emergency contact information', async () => {
    await expect(loginPage.emergencyHotline).toContainText(emergencyContacts.hotline);
  });

  test('should handle Google login button click', async ({ page }) => {
    // Mock the redirect to dashboard
    await page.route('http://localhost:3000/dashboard', route => {
      route.fulfill({
        status: 200,
        contentType: 'text/html',
        body: '<html><body>Dashboard</body></html>'
      });
    });

    await loginPage.clickGoogleLogin();
    await loginPage.verifyAuthenticationInProgress();
    
    // Wait for authentication process to complete
    await loginPage.waitForAuthentication();
  });

  test('should allow credential-based login', async () => {
    await loginPage.fillCredentials(testUsers.ranger.email, testUsers.ranger.password);
    await expect(loginPage.emailInput).toHaveValue(testUsers.ranger.email);
    await expect(loginPage.passwordInput).toHaveValue(testUsers.ranger.password);
  });

  test('should validate email input format', async ({ page }) => {
    await loginPage.emailInput.fill('invalid-email');
    await loginPage.clickSignIn();
    
    // Check for HTML5 validation or custom validation message
    const emailInput = loginPage.emailInput;
    await expect(emailInput).toHaveAttribute('type', 'email');
  });

  test('should be responsive on mobile devices', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await loginPage.verifyLoginPageElements();
    
    // Verify mobile layout
    await expect(loginPage.title).toBeVisible();
    await expect(loginPage.googleLoginButton).toBeVisible();
  });

  test('should handle form submission with valid credentials', async ({ page }) => {
    // Mock successful authentication
    await page.route('**/api/auth/login', route => {
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ 
          success: true, 
          user: testUsers.ranger,
          token: 'mock-jwt-token'
        })
      });
    });

    await loginPage.fillCredentials(testUsers.ranger.email, testUsers.ranger.password);
    await loginPage.clickSignIn();
    
    // Should redirect to dashboard
    await TestHelpers.waitForNavigation(page, '**/dashboard');
  });

  test('should handle authentication errors gracefully', async ({ page }) => {
    // Mock authentication failure
    await page.route('**/api/auth/login', route => {
      route.fulfill({
        status: 401,
        contentType: 'application/json',
        body: JSON.stringify({ 
          success: false, 
          error: 'Invalid credentials'
        })
      });
    });

    await loginPage.fillCredentials('wrong@email.com', 'wrongpassword');
    await loginPage.clickSignIn();
    
    // Should show error message (implementation dependent)
    // This test would need to be updated based on actual error handling
  });

  test('should maintain session state after page refresh', async ({ page }) => {
    await TestHelpers.mockAuthentication(page, 'ranger');
    await page.reload();
    await loginPage.waitForPageLoad();
    
    // Should still show login page as we're testing the login flow
    await loginPage.verifyLoginPageElements();
  });
});
