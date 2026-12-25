import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "coverage", "reports"] },
  ...tseslint.configs.recommended,
);
