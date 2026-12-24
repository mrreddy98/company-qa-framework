# Test a React app

For React with TypeScript or JavaScript, with or without Tailwind. Browser tests come from [web-any](../web-any/README.md); read that page too. **Developers own these tests**; an SDET helps.

## Set up

You need Node.js 22.22 or 24.15 and newer. In the app's folder:

```bash
npm install --save-dev vitest @vitest/coverage-v8 jsdom msw \
  @testing-library/react @testing-library/dom @testing-library/user-event @testing-library/jest-dom
```

Copy from `example/`: the `test` part of `vite.config.ts`, `src/test-setup.ts` and the `test:*` scripts in `package.json`.

| Test | Where | Command |
| :--- | :--- | :--- |
| Plain functions | `src/quantity.test.ts`, next to the code | `npm run test:unit` |
| Components, with a fake backend | `src/OrderForm.test.tsx`, next to the code | `npm run test:unit` |
| Whole pages in a browser | `tests/e2e/`, `tests/accessibility/` | `npm run test:e2e`, `npm run test:a11y` |

Screenshots (`test:visual`) are not in this example: take them from web-any when you want them.

## Write the first test

```tsx
test("[P0] an invalid quantity is explained and never sent", async () => {
  const user = userEvent.setup();
  render(<OrderForm />);
  await user.type(screen.getByLabelText("Quantity"), "00"); // 1 becomes 100
  await user.click(screen.getByRole("button", { name: "Place order" }));
  expect(screen.getByText("Enter a number from 1 to 99")).toBeInTheDocument();
});
```

For each component that loads or saves data, test four states: loading, success, empty or invalid, and failed. `OrderForm.test.tsx` shows a server error, no network and a broken reply.

| Good | Bad |
| :--- | :--- |
| Finds elements by label or role | Finds them by class name or `data-testid` first |
| Fakes the network with MSW | Mocks your own `fetch` wrapper or hooks |
| Checks the text the user sees | Checks state, props or how often a component rendered |
| `await screen.findByText(...)` | `setTimeout`, or a large snapshot nobody reads |

**In CI:** copy `ci.yml` to `.github/workflows/qa.yml`. Every result then passes the same quality gate as all other apps.

## Tailwind

Component tests run in jsdom, which has no layout and does not load the generated CSS. So never test that an element has the class `bg-blue-700`. Test the result in a browser instead: `tests/e2e/order.spec.ts` checks both sides of the `sm:` breakpoint, and `tests/accessibility/` checks colour contrast, including the error state.

## Other stacks

- **JavaScript:** the same tests work as `.jsx` and `.js`. Remove `tsc` from `test:static`.
- **Next.js:** test client components this way. Test async server components and routes through the browser.
- **Vue, Svelte:** keep Vitest and MSW; use `@testing-library/vue` or `@testing-library/svelte`.
- **Angular:** use the test runner that `ng test` sets up, and `@testing-library/angular`.
- **Jest or another tool:** name it in `qa.yaml`. It must write JUnit XML and lcov.

**Tested here:** Node.js 22, React 19, Tailwind 4, Chromium. The stacks in the list above were not run.
