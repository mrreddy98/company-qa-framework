import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["tests/**/*.test.ts"],
    reporters: ["default", "junit"],
    outputFile: { junit: "reports/junit/all.xml" },
    coverage: {
      include: ["src/**/*.ts"], // counts files that no test imports
      exclude: ["src/server.ts"], // only opens the port; covered by test:performance
      reporter: ["text", "lcov"],
    },
  },
});
