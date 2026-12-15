import { defineConfig, loadEnv } from "vite"; import react from "@vitejs/plugin-react";

const API = ["/health", "/import", "/series", "/summary", "/report", "/forecast", "/status", "/table", "/products", "/runs", "/accuracy"];

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const target = env.VITE_ENGINE_URL || "http://localhost:8000";
  return { plugins: [react()], server: { proxy: Object.fromEntries(API.map(p => [p, { target, changeOrigin: true }])) } };
});
