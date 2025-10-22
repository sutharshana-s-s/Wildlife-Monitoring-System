import { Page, Locator, expect } from '@playwright/test';

export class LoginPage {
  readonly page: Page;
  readonly googleLoginButton: Locator;
  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly signInButton: Locator;
  readonly loadingSpinner: Locator;
  readonly emergencyHotline: Locator;
  readonly title: Locator;
  readonly subtitle: Locator;

  constructor(page: Page) {
    this.page = page;
    this.googleLoginButton = page.getByRole('button', { name: /continue with google/i });
    this.emailInput = page.getByLabel('Official Email');
    this.passwordInput = page.getByLabel('Password');
    this.signInButton = page.getByRole('button', { name: /sign in/i });
    this.loadingSpinner = page.locator('.animate-spin');
    this.emergencyHotline = page.getByText('📞 1800-XXX-WILD (9453)');
    this.title = page.getByRole('heading', { name: /wildlife monitoring system/i });
    this.subtitle = page.getByText('Bandipur-Mysore Highway Area');
  }

  async goto() {
    await this.page.goto('http://localhost:3000/');
  }

  async waitForPageLoad() {
    await this.page.waitForLoadState('networkidle');
    await expect(this.title).toBeVisible();
  }

  async clickGoogleLogin() {
    await this.googleLoginButton.click();
  }

  async fillCredentials(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
  }

  async clickSignIn() {
    await this.signInButton.click();
  }

  async waitForAuthentication() {
    // Wait for loading spinner to appear and disappear
    await expect(this.loadingSpinner).toBeVisible();
    await expect(this.loadingSpinner).not.toBeVisible();
  }

  async verifyLoginPageElements() {
    await expect(this.title).toBeVisible();
    await expect(this.subtitle).toBeVisible();
    await expect(this.googleLoginButton).toBeVisible();
    await expect(this.emailInput).toBeVisible();
    await expect(this.passwordInput).toBeVisible();
    await expect(this.emergencyHotline).toBeVisible();
  }

  async verifyAuthenticationInProgress() {
    await expect(this.loadingSpinner).toBeVisible();
    // await expect(this.googleLoginButton).toContainText('Authenticating...');
  }
}
