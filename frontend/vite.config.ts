import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const API = ["/ask", "/search", "/modeles", "/references", "/documents"];

export default defineConfig({
  base: "/web/",
  plugins: [react(), tailwindcss()],
  build: {
    outDir: "../src/legi_rag/interfaces/web", // servi par FastAPI
    emptyOutDir: true,
    assetsInlineLimit: 0, // la politique de sécurité refuse les polices en « data: »
  },
  server: { proxy: Object.fromEntries(API.map((path) => [path, "http://127.0.0.1:8000"])) },
  test: { environment: "jsdom" },
});
