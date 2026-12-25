import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "e2e",
  testIgnore: process.env.DJ_ACCESS_TEST ? [] : ["**/access.spec.ts"],
  use: {
    baseURL:
      process.env.DJ_ACCESS_TEST === "1"
        ? "http://127.0.0.1:8011"
        : process.env.DJ_STACK === "1"
          ? "http://127.0.0.1:8080"
          : "http://127.0.0.1:5173",
    launchOptions: {
      executablePath: process.env.CI ? undefined : "/usr/bin/chromium",
    },
  },
});
