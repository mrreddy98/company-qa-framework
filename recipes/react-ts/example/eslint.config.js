import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "coverage", "reports", "playwright-report", "test-results"] },
  ...tseslint.configs.recommended,
  { files: ["src/**"], ...reactHooks.configs.flat.recommended },
);
