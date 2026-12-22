import js from "@eslint/js";
import { defineConfig } from "eslint/config";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

export default defineConfig(
  { ignores: ["dist/**", "node_modules/**", "**/*.test.tsx", "**/test-setup.ts"] },
  js.configs.recommended,
  tseslint.configs.recommended,
  { files: ["**/*.{ts,tsx}"], ...reactHooks.configs.flat.recommended },
);
