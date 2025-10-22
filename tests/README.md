# Wildlife Monitoring System - Playwright Tests

This directory contains comprehensive end-to-end tests for the Wildlife Monitoring System using Playwright.

## Test Structure

```
tests/
├── page-objects/          # Page Object Model classes
│   ├── login-page.ts      # Login page interactions
│   └── dashboard-page.ts  # Dashboard page interactions
├── fixtures/              # Test data and constants
│   └── test-data.ts       # Mock data for tests
├── utils/                 # Test utilities and helpers
│   └── test-helpers.ts    # Common test functions
├── setup.ts              # Test setup and fixtures
├── global-setup.ts       # Global test setup
├── global-teardown.ts    # Global test cleanup
├── login.spec.ts         # Login page tests
├── dashboard.spec.ts     # Dashboard tests
├── integration.spec.ts   # End-to-end integration tests
└── README.md            # This file
```

## Running Tests

### Prerequisites
1. Install dependencies: `npm install`
2. Install Playwright browsers: `npm run test:install`
3. Start the development server: `npm run dev`

### Test Commands

```bash
# Run all tests
npm test

# Run tests with UI mode (interactive)
npm run test:ui

# Run tests in headed mode (see browser)
npm run test:headed

# Debug tests step by step
npm run test:debug

# Show test report
npm run test:report
```

### Running Specific Tests

```bash
# Run only login tests
npx playwright test login.spec.ts

# Run only dashboard tests
npx playwright test dashboard.spec.ts

# Run tests for specific browser
npx playwright test --project=chromium

# Run tests in specific directory
npx playwright test tests/page-objects/
```

## Test Features

### Page Object Model
- **LoginPage**: Handles all login page interactions
- **DashboardPage**: Manages dashboard functionality
- Encapsulates selectors and actions for better maintainability

### Test Data
- **testUsers**: Different user roles (ranger, community, admin)
- **testLocations**: Wildlife monitoring locations
- **testWildlifeData**: Mock wildlife activity data
- **testAlerts**: Sample alert data

### Test Utilities
- **TestHelpers**: Common functions for test setup and assertions
- Mock API responses
- Authentication simulation
- Geolocation mocking
- Network condition simulation

## Test Coverage

### Login Page Tests
- ✅ Page element visibility
- ✅ Google authentication flow
- ✅ Credential-based login
- ✅ Form validation
- ✅ Mobile responsiveness
- ✅ Error handling

### Dashboard Tests
- ✅ Dashboard element display
- ✅ Search functionality
- ✅ User menu and logout
- ✅ Mobile navigation
- ✅ Wildlife activity display
- ✅ Alerts section
- ✅ Map interactions
- ✅ Risk level badges
- ✅ Real-time updates
- ✅ Geolocation features

### Integration Tests
- ✅ Complete user journey
- ✅ Multi-user role testing
- ✅ Session management
- ✅ Performance testing
- ✅ Error recovery
- ✅ Mobile responsive flow

## Configuration

The tests are configured in `playwright.config.ts` with:
- Multiple browser support (Chrome, Firefox, Safari)
- Mobile device testing
- Automatic dev server startup
- Screenshot and video recording on failure
- HTML and JSON reporting

## Best Practices

1. **Page Object Model**: Use page objects to encapsulate page interactions
2. **Test Data**: Keep test data in fixtures for reusability
3. **Assertions**: Use meaningful assertions with proper error messages
4. **Mocking**: Mock external APIs and services for reliable tests
5. **Cleanup**: Always clean up test state between tests
6. **Parallel Execution**: Tests run in parallel by default for faster execution

## Debugging

### Visual Debugging
```bash
# Run with UI mode for step-by-step debugging
npm run test:ui

# Run in headed mode to see browser actions
npm run test:headed
```

### Console Debugging
```bash
# Run with debug mode
npm run test:debug

# Add console.log statements in tests for debugging
```

### Screenshots and Videos
- Screenshots are automatically taken on test failures
- Videos are recorded for failed tests
- Reports are generated in `test-results/` directory

## Continuous Integration

The tests are configured to run in CI environments with:
- Retry logic for flaky tests
- Proper timeout handling
- Browser installation in CI
- Test result reporting

## Maintenance

### Adding New Tests
1. Create page objects for new pages
2. Add test data to fixtures
3. Write test cases following existing patterns
4. Update this README if needed

### Updating Selectors
- Update page objects when UI changes
- Use data-testid attributes for stable selectors
- Avoid brittle CSS selectors

### Performance
- Keep tests focused and fast
- Use parallel execution
- Mock external dependencies
- Clean up resources properly
