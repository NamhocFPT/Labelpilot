import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// COOP/COEP để onnxruntime-web dùng được WASM đa luồng (SharedArrayBuffer).
const isolation = {
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Embedder-Policy": "require-corp",
};

export default defineConfig({
  plugins: [react()],
  server: { headers: isolation },
  preview: { headers: isolation },
  resolve: { alias: { "@shared": new URL("../shared", import.meta.url).pathname } },
  optimizeDeps: { exclude: ["onnxruntime-web"] },
});
