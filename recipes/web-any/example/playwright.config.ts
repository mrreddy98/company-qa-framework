import { defineConfig, devices } from "@playwright/test";

// The tests are the same everywhere. QA_ENV says where, BASE_URL gives the address.
const environment = (process.env.QA_ENV ??= "local");
if (!["local", "dev", "staging", "prod"].includes(environment)) {
  throw new Error(`QA_ENV is "${environment}"; use local, dev, staging or prod`);
}
if (environment !== "local" && !process.env.BASE_URL) {
  throw new Error(`Set BASE_URL to the address of ${environment}`);
}
const isProduction = environment === "prod";
const baseURL = process.env.BASE_URL ?? "http://127.0.0.1:4173";
// Use a browser that is already installed, for machines that cannot download one.
const executablePath = process.env.PW_CHROMIUM_PATH || undefined;
const chromium = { launchOptions: { executablePath } };
// One report per npm script, so test:a11y does not overwrite the report of test:e2e.
const run = (process.env.npm_lifecycle_event ?? "playwright").replaceAll(":", "-");

export default defineConfig({
  testDir: "tests",
  fullyParallel: true,
  grep: isProduction ? /\[prod-safe\]/ : undefined, // read-only tests, marked by hand
  forbidOnly: !!process.env.CI, // a forgotten test.only must not hide the other tests
  retries: process.env.CI ? 1 : 0,
  reporter: [
    ["list"],
    ["junit", { outputFile: `reports/junit/${run}.xml` }],
    ["html", { open: "never" }],
  ],
  use: {
    baseURL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    // Requests sent by a service worker would pass the write lock in tests/support.ts.
    serviceWorkers: isProduction ? "block" : "allow",
  },
  expect: { toHaveScreenshot: { maxDiffPixelRatio: 0.01 } },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"], ...chromium } },
    { name: "mobile-chrome", use: { ...devices["Pixel 7"], ...chromium } },
    { name: "firefox", use: devices["Desktop Firefox"] },
    { name: "webkit", use: devices["Desktop Safari"] },
    { name: "mobile-safari", use: devices["iPhone 15"] },
  ],
  webServer: process.env.BASE_URL
    ? undefined
    : { command: "npm start", url: baseURL, reuseExistingServer: !process.env.CI },
});
