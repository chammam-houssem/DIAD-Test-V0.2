import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test-setup.js"],
    // e2e/ holds Playwright specs (run via `npm run test:browser`), not vitest.
    exclude: ["**/node_modules/**", "**/dist/**", "e2e/**"],
  },
});
