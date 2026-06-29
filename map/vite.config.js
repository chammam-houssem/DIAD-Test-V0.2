import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Standalone, no-backend dev/build setup for the DIAD rule map.
export default defineConfig({
  plugins: [react()],
});
