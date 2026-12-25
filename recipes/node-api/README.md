# Test a Node.js API

For Express, Fastify, NestJS, Koa and similar. **Developers own these tests**; an SDET helps.

## Set up

You need Node.js 22.18 or newer. In the app's folder:

```bash
npm install --save-dev vitest @vitest/coverage-v8 supertest ajv autocannon
```

Copy `vitest.config.ts` and the `test:*` scripts from `example/`. Export a function that builds the app **without** opening a port, like `createApp` in `src/app.ts`, so tests can call it directly.

| Folder | Question it answers | Command |
| :--- | :--- | :--- |
| `tests/unit/` | Are the rules and sums right? | `npm run test:unit` |
| `tests/integration/` | Do routes, validation and the database work together? | `npm run test:integration` |
| `tests/contract/` | Do the replies match `openapi.json`? | `npm run test:contract` |
| `tests/resilience/` | What if another service is slow or down, or we restart? | `npm run test:resilience` |
| `tests/performance/` | Is it fast enough? | `npm run test:performance` |

`npm test` runs the first four together and measures coverage. This is what CI uses.

## Write the first test

```ts
test("[P0] quantity 0 is refused and nothing is saved", async () => {
  const response = await request(app).post("/orders").send({ item: "Pen", quantity: 0 });
  expect(response.status).toBe(400);
  expect(orderCount()).toBe(0);
});
```

For each route test: success, both sides of each limit, missing and wrong fields, not found, and a failing database or service. With logins, also test no login and the wrong user.

| Good | Bad |
| :--- | :--- |
| A real, empty database for each test | A mocked database that accepts any SQL |
| Checks status, body **and** what was saved | Checks only `status === 200` |
| Expects exact errors, without internal details | Accepts any 4xx |
| Fakes only services you do not own | Calls the real third-party service |

**In CI:** copy `ci.yml` to `.github/workflows/qa.yml`. Every result then passes the same quality gate as all other apps.

## Good to know

- The example uses SQLite because Node.js contains it. Test with the **same database product** as production, for example in a container that CI starts.
- The load test runs for five seconds against a local server. It catches large slowdowns, not capacity limits. Set `MAX_P99_MS` for your API.
- `npm audit` checks dependencies only. For code and secrets see `non_functional/security/`.
- Jest or `node:test` instead of Vitest is fine. Name it in `qa.yaml`.

**Tested here:** Node.js 22 with Express 5. Other frameworks were not run.
