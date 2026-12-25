import { defineConfig, devices } from "@playwright/test";

// These tests stop and update the server, so they only run against the local server that
// tests/server.ts starts. For checks of a deployed site, use the web-any recipe.
export default defineConfig({
  testDir: "tests",
  forbidOnly: !!process.env.CI,
  reporter: [
    ["list"],
    ["junit", { outputFile: "reports/junit/pwa.xml" }],
    ["html", { open: "never" }],
  ],
  use: {
    ...devices["Pixel 7"],
    trace: "retain-on-failure",
    // Use a browser that is already installed, for machines that cannot download one.
    launchOptions: { executablePath: process.env.PW_CHROMIUM_PATH || undefined },
  },
});
