import { Page, expect } from '@playwright/test';

export class TestHelpers {
  static async waitForNavigation(page: Page, url: string, timeout = 10000) {
    // await page.waitForURL(url, { timeout });
  }

  static async takeScreenshot(page: Page, name: string) {
    await page.screenshot({ 
      path: `test-results/screenshots/${name}-${Date.now()}.png`,
      fullPage: true 
    });
  }

  static async mockApiResponse(page: Page, url: string, response: any) {
    await page.route(url, route => {
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(response)
      });
    });
  }

  static async mockAuthentication(page: Page, userRole: string = 'ranger') {
    // Mock successful authentication
    await page.addInitScript((role) => {
      window.localStorage.setItem('userRole', role);
      window.localStorage.setItem('isAuthenticated', 'true');
    }, userRole);
  }

  static async clearAuthentication(page: Page) {
    await page.addInitScript(() => {
      window.localStorage.removeItem('userRole');
      window.localStorage.removeItem('isAuthenticated');
    });
  }

  static async simulateSlowNetwork(page: Page) {
    await page.route('**/*', route => {
      setTimeout(() => route.continue(), 1000);
    });
  }

  static async verifyPageTitle(page: Page, expectedTitle: string) {
    await expect(page).toHaveTitle(expectedTitle);
  }

  static async verifyPageUrl(page: Page, expectedUrl: string) {
    await expect(page).toHaveURL(expectedUrl);
  }

  static async waitForElementToBeVisible(page: Page, selector: string, timeout = 5000) {
    await page.waitForSelector(selector, { state: 'visible', timeout });
  }

  static async waitForElementToBeHidden(page: Page, selector: string, timeout = 5000) {
    await page.waitForSelector(selector, { state: 'hidden', timeout });
  }

  static async scrollToElement(page: Page, selector: string) {
    await page.locator(selector).scrollIntoViewIfNeeded();
  }

  static async fillFormField(page: Page, label: string, value: string) {
    const field = page.getByLabel(label);
    await field.fill(value);
  }

  static async clickButtonByText(page: Page, text: string) {
    await page.getByRole('button', { name: text }).click();
  }

  static async verifyTextContent(page: Page, selector: string, expectedText: string) {
    await expect(page.locator(selector)).toContainText(expectedText);
  }

  static async verifyElementCount(page: Page, selector: string, expectedCount: number) {
    await expect(page.locator(selector)).toHaveCount(expectedCount);
  }

  static async waitForApiCall(page: Page, urlPattern: string) {
    await page.waitForResponse(response => 
      response.url().includes(urlPattern) && response.status() === 200
    );
  }

  static async mockGeolocation(page: Page, latitude: number, longitude: number) {
    await page.addInitScript(({ lat, lng }) => {
      navigator.geolocation = {
        getCurrentPosition: (success) => {
          success({
            coords: {
              latitude: lat,
              longitude: lng,
              accuracy: 20,
              altitude: null,
              altitudeAccuracy: null,
              heading: null,
              speed: null
            },
            timestamp: Date.now()
          } as GeolocationPosition);
        },
        watchPosition: () => 1,
        clearWatch: () => {}
      } as Geolocation;
    }, { lat: latitude, lng: longitude });
  }
}
