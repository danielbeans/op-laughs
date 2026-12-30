import js from "@eslint/js"
import query from "@tanstack/eslint-plugin-query"
import { defineConfig, globalIgnores } from "eslint/config"
import reactHooks from "eslint-plugin-react-hooks"
import globals from "globals"
import tseslint from "typescript-eslint"

export default defineConfig([
  globalIgnores(["dist", "**/*.gen.ts"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      js.configs.recommended,
      tseslint.configs.recommended,
      reactHooks.configs.flat.recommended,
      query.configs["flat/recommended"],
    ],
    languageOptions: {
      globals: globals.browser,
    },
  },
])
