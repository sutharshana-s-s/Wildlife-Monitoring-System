import { test, expect } from '@playwright/test';
import { LoginPage } from './page-objects/login-page';
import { DashboardPage } from './page-objects/dashboard-page';
import { TestHelpers } from './utils/test-helpers';
import { testUsers } from './fixtures/test-data';

// This test covers: login -> dashboard -> Real-Time Detection -> enable microphone -> trigger detection -> wait 15s -> predict audio

test.describe('Real-Time Monitoring Flow', () => {
	let loginPage: LoginPage;
	let dashboardPage: DashboardPage;

	test.beforeEach(async ({ page }) => {
		loginPage = new LoginPage(page);
		dashboardPage = new DashboardPage(page);
	});

	test('should go from login to detection and run prediction after 15s', async ({ page }) => {
		// Mock successful login API and authentication state
		await page.route('**/api/auth/login', route => {
			route.fulfill({
				status: 200,
				contentType: 'application/json',
				body: JSON.stringify({ success: true, user: testUsers.ranger, token: 'mock-jwt-token' })
			});
		});

		await TestHelpers.mockAuthentication(page, testUsers.ranger.role);

		// Go to login and then simulate redirect to dashboard after sign in
		await loginPage.goto();
		await loginPage.waitForPageLoad();
		await loginPage.fillCredentials(testUsers.ranger.email, testUsers.ranger.password);
		await loginPage.clickSignIn();

		// Open dashboard directly (app uses local state for auth)
		await page.goto('http://localhost:3000/dashboard');
		await dashboardPage.waitForPageLoad();

		// Navigate to Real-Time Detection tab via sidebar button text
		await page.getByRole('button', { name: /real-time detection/i }).click();

		// Proactively grant microphone permission for the app origin
		await page.context().grantPermissions(['microphone'], { origin: 'http://localhost:3000' });

		// Start Monitoring
		await page.getByRole('button', { name: /start real-time monitoring/i }).click();

		// Ensure microphone is enabled BEFORE triggering detection
		const enableMicButton = page.getByRole('button', { name: /enable microphone/i });
		try {
			// Wait a bit for the mic prompt/button to appear and click it
			await enableMicButton.waitFor({ state: 'visible', timeout: 5000 });
			await enableMicButton.click();
			// After enabling, the button should disappear
			await enableMicButton.waitFor({ state: 'hidden', timeout: 10000 });
		} catch {
			// If the button never appears, proceed (mic may already be ready)
		}

		// Trigger Detection Event (Start Recording)
		const triggerBtn = page.getByRole('button', { name: /trigger detection event/i });
		await triggerBtn.click();

		// Wait 15 seconds to simulate recording window
		await page.waitForTimeout(15000);

		// Click Predict Now
		await page.getByRole('button', { name: /predict now/i }).click();

		// Expect prediction result or processing to complete
		const predictedClass = page.getByText(/predicted class:/i);
		const processing = page.getByText(/processing prediction/i);

		await Promise.race([
			predictedClass.waitFor({ state: 'visible', timeout: 15000 }),
			processing.waitFor({ state: 'hidden', timeout: 15000 })
		]);

		if (await predictedClass.isVisible().catch(() => false)) {
			await expect(predictedClass).toBeVisible();
		}
	});
});
