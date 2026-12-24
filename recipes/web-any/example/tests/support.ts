import { test as base, type BrowserContext } from "@playwright/test";

export { expect } from "@playwright/test";

const READ_ONLY = ["GET", "HEAD", "OPTIONS"];

/** Stop every browser request that could change data. */
export async function blockWrites(context: BrowserContext) {
  await context.route("**/*", (route) =>
    READ_ONLY.includes(route.request().method()) ? route.fallback() : route.abort(),
  );
}

/** Use this `test` in every file: in production it blocks writes from the pages under test. */
export const test = base.extend({
  context: async ({ context }, use) => {
    if (process.env.QA_ENV === "prod") await blockWrites(context);
    await use(context);
  },
});
