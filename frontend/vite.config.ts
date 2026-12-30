import { resolve } from "node:path"
import tailwindcss from "@tailwindcss/vite"
import { tanstackRouter } from "@tanstack/router-plugin/vite"
import react from "@vitejs/plugin-react"
import { loadEnv } from "vite"
import { defineConfig } from "vitest/config"

export default defineConfig(({ mode }) => {
  // The repo's .env; real environment variables win over it.
  const env = loadEnv(mode, resolve(import.meta.dirname, ".."), [
    "API_PORT",
    "WEB_PORT",
  ])
  return {
    plugins: [
      // Tests must not rewrite routeTree.gen.ts, or a stale one would go unseen.
      !process.env.VITEST && tanstackRouter(),
      react(),
      tailwindcss(),
    ],
    resolve: {
      alias: {
        "@": resolve(import.meta.dirname, "./src"),
      },
    },
    server: {
      port: Number(env.WEB_PORT ?? 5173),
      strictPort: true,
      proxy: { "/api": `http://localhost:${env.API_PORT ?? 8080}` },
    },
    test: {
      environment: "jsdom",
      setupFiles: "./src/test/setup.ts",
    },
  }
})
