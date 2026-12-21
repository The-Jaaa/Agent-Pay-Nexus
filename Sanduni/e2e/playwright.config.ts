import { defineConfig } from "@playwright/test";
import { apiOrigin, webOrigin } from "./settings.mjs";

export default defineConfig({
  testDir: "./tests",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  forbidOnly: Boolean(process.env.CI),
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: webOrigin,
    browserName: "chromium",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  webServer: [
    {
      command: "node start-server.mjs backend",
      url: `${apiOrigin}/api`,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
    {
      command: "node start-server.mjs frontend",
      url: webOrigin,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
  ],
});
