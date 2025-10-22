import { Page, Locator, expect } from '@playwright/test';

export class DashboardPage {
  readonly page: Page;
  readonly userMenu: Locator;
  readonly logoutButton: Locator;
  readonly searchInput: Locator;
  readonly mapView: Locator;
  readonly alertsSection: Locator;
  readonly wildlifeActivity: Locator;
  readonly riskLevelBadges: Locator;
  readonly navigationMenu: Locator;
  readonly mobileMenuButton: Locator;
  readonly mobileMenuClose: Locator;

  constructor(page: Page) {
    this.page = page;
    this.userMenu = page.getByRole('button', { name: /user/i });
    this.logoutButton = page.getByRole('button', { name: /log out/i });
    this.searchInput = page.getByPlaceholder(/search/i);
    this.mapView = page.locator('[data-testid="map-view"]');
    this.alertsSection = page.locator('[data-testid="alerts-section"]');
    this.wildlifeActivity = page.locator('[data-testid="wildlife-activity"]');
    this.riskLevelBadges = page.locator('[data-testid="risk-badge"]');
    this.navigationMenu = page.locator('[data-testid="navigation-menu"]');
    this.mobileMenuButton = page.getByRole('button', { name: /menu/i });
    this.mobileMenuClose = page.getByRole('button', { name: /close/i });
  }

  async goto() {
    await this.page.goto('/dashboard');
  }

  async waitForPageLoad() {
    await this.page.waitForLoadState('domcontentloaded');
    // Wait for dashboard content to load
    await expect(this.searchInput).toBeVisible();
  }

  async searchForLocation(query: string) {
    await this.searchInput.fill(query);
    await this.searchInput.press('Enter');
  }

  async openUserMenu() {
    await this.userMenu.click();
  }

  async logout() {
    await this.openUserMenu();
    await this.logoutButton.click();
  }

  async toggleMobileMenu() {
    await this.mobileMenuButton.click();
  }

  async closeMobileMenu() {
    await this.mobileMenuClose.click();
  }

  async verifyDashboardElements() {
    await expect(this.searchInput).toBeVisible();
    // await expect(this.userMenu).toBeVisible();
  }

  async verifyRiskLevelBadge(level: string) {
    const badge = this.page.locator(`[data-testid="risk-badge-${level.toLowerCase()}"]`);
    await expect(badge).toBeVisible();
  }

  async verifyWildlifeActivity() {
    await expect(this.wildlifeActivity).toBeVisible();
  }

  async verifyAlertsSection() {
    await expect(this.alertsSection).toBeVisible();
  }

  async clickOnMapLocation(x: number, y: number) {
    await this.mapView.click({ position: { x, y } });
  }

  async verifyNavigationMenu() {
    await expect(this.navigationMenu).toBeVisible();
  }
}
