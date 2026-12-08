import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";

export default defineConfig({
  build: {
    assetsInlineLimit: Infinity,
    cssCodeSplit: false,
    emptyOutDir: true,
    outDir: ".standalone-build",
  },
  plugins: [react(), viteSingleFile()],
});
