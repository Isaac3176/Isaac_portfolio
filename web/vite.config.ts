import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Served from GitHub Pages at /<repo>/. BASE_PATH lets CI or a future host override it.
export default defineConfig({
  base: process.env.BASE_PATH ?? "/Isaac_portfolio/",
  plugins: [react()],
});
