#!/usr/bin/env node

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

console.log('🚀 Wildlife Monitoring System - Test Runner');
console.log('==========================================\n');

// Check if dev server is running
function checkDevServer() {
  try {
    const response = execSync('curl -s -o /dev/null -w "%{http_code}" http://localhost:3000', { 
      encoding: 'utf8',
      timeout: 5000 
    });
    return response.trim() === '200';
  } catch (error) {
    return false;
  }
}

// Start dev server if not running
function startDevServer() {
  console.log('📡 Starting development server...');
  try {
    execSync('npm run dev', { 
      stdio: 'pipe',
      detached: true 
    });
    console.log('✅ Development server started');
  } catch (error) {
    console.log('⚠️  Could not start dev server automatically');
    console.log('   Please run "npm run dev" in another terminal');
  }
}

// Main test runner
async function runTests() {
  try {
    // Check if tests directory exists
    if (!fs.existsSync('tests')) {
      console.log('❌ Tests directory not found');
      process.exit(1);
    }

    // Check if Playwright is installed
    try {
      execSync('npx playwright --version', { stdio: 'pipe' });
    } catch (error) {
      console.log('📦 Installing Playwright...');
      execSync('npm install --save-dev @playwright/test', { stdio: 'inherit' });
      execSync('npx playwright install', { stdio: 'inherit' });
    }

    // Check dev server
    if (!checkDevServer()) {
      startDevServer();
      console.log('⏳ Waiting for server to start...');
      await new Promise(resolve => setTimeout(resolve, 5000));
    }

    console.log('🧪 Running Playwright tests...\n');

    // Run tests based on command line arguments
    const args = process.argv.slice(2);
    let command = 'npx playwright test';

    if (args.includes('--ui')) {
      command += ' --ui';
    } else if (args.includes('--headed')) {
      command += ' --headed';
    } else if (args.includes('--debug')) {
      command += ' --debug';
    } else if (args.includes('--report')) {
      command = 'npx playwright show-report';
    }

    // Add specific test files if provided
    const testFiles = args.filter(arg => arg.endsWith('.spec.ts'));
    if (testFiles.length > 0) {
      command += ' ' + testFiles.join(' ');
    }

    execSync(command, { stdio: 'inherit' });

    console.log('\n✅ Tests completed successfully!');
    
    if (!args.includes('--ui') && !args.includes('--debug')) {
      console.log('\n📊 To view the test report, run:');
      console.log('   npm run test:report');
    }

  } catch (error) {
    console.log('\n❌ Tests failed:', error.message);
    process.exit(1);
  }
}

// Help text
if (process.argv.includes('--help') || process.argv.includes('-h')) {
  console.log(`
Usage: node run-tests.js [options] [test-files]

Options:
  --ui       Run tests in UI mode (interactive)
  --headed   Run tests in headed mode (see browser)
  --debug    Run tests in debug mode
  --report   Show test report
  --help     Show this help message

Examples:
  node run-tests.js                    # Run all tests
  node run-tests.js --ui               # Run tests in UI mode
  node run-tests.js login.spec.ts      # Run specific test file
  node run-tests.js --headed --debug   # Run in headed debug mode

Test Files:
  login.spec.ts        - Login page tests
  dashboard.spec.ts    - Dashboard tests
  integration.spec.ts  - Integration tests
  example.spec.ts      - Example tests
`);
  process.exit(0);
}

runTests();
