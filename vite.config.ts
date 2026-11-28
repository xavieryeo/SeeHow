import { defineConfig } from "vitest/config";

export default defineConfig({
  root: "frontend",
  server: {
    host: "127.0.0.1",
    port: 1420,
    strictPort: true,
  },
  clearScreen: false,
  test: {
    environment: "jsdom",
    include: ["tests/**/*.test.tsx"],
  },
});
