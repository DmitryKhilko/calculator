// trace-unit: code:ui.viteConfig | implements: ADR-001 AR-CALC-001 SR-001
import { defineConfig } from "vite";

export default defineConfig({
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
});
