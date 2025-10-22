import { chromium, FullConfig } from '@playwright/test';

async function globalSetup(config: FullConfig) {
  console.log('Setting up global test environment...');
  
  // Start the development server if not already running
  const browser = await chromium.launch();
  const page = await browser.newPage();
  
  try {
    // Check if the application is accessible
    await page.goto('http://localhost:3000', { timeout: 30000 });
    console.log('Application is accessible at http://localhost:3000');
  } catch (error) {
    console.warn('Application may not be running. Make sure to start the dev server with "npm run dev"');
  }
  
  await browser.close();
  console.log('Global setup completed');
}

export default globalSetup;
