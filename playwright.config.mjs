import {defineConfig, devices} from '@playwright/test';

const origin = 'http://127.0.0.1:4173';
export default defineConfig({
  testDir: './tests/browser',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: 0,
  workers: 2,
  timeout: 30_000,
  expect: {timeout: 5_000},
  outputDir: 'output/playwright/results',
  reporter: [
    ['list'],
    ['html', {outputFolder: 'output/playwright/report', open: 'never'}],
  ],
  use: {
    baseURL: origin + '/TLA-learning-lab/',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    serviceWorkers: 'block',
  },
  projects: [
    {name: 'chromium', use: {...devices['Desktop Chrome']}},
    {name: 'firefox', use: {...devices['Desktop Firefox']}},
  ],
  webServer: {
    command: 'node scripts/serve-site.mjs',
    url: origin + '/TLA-learning-lab/',
    reuseExistingServer: false,
    timeout: 15_000,
  },
});
