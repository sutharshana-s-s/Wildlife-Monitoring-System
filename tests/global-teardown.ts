import { FullConfig } from '@playwright/test';

async function globalTeardown(config: FullConfig) {
  console.log('Cleaning up global test environment...');
  
  // Add any global cleanup logic here
  // For example: stopping test servers, cleaning up test data, etc.
  
  console.log('Global teardown completed');
}

export default globalTeardown;
