# Test a React Native app

For React Native with or without Expo. **Developers own these tests**; an SDET helps. Tests on a phone or emulator come from [mobile-any](../mobile-any/README.md); read that page next.

## Set up

```bash
npm install --save-dev jest jest-junit @react-native/jest-preset @testing-library/react-native test-renderer
```

Copy from `example/`: the `jest` part and the scripts in `package.json`, and `qa.yaml`, so that the `android/` and `ios/` folders are not planned as separate apps. With Expo, use the `jest-expo` preset instead. Add `reports/` to `.gitignore`.

| Test | Where | Needs a device? |
| :--- | :--- | :--- |
| Rules and calculations | `src/orderTotal.test.ts` | No |
| Components | `src/OrderSummary.test.tsx` | No |
| Whole user journeys | `maestro/` | Yes |

## Write the first component test

```tsx
test('[P0] shows the discounted total and pays that amount', async () => {
  const onPay = jest.fn();
  await render(<OrderSummary lines={[{ unitPriceCents: 10_005, quantity: 1 }]} onPay={onPay} />);
  await fireEvent.press(screen.getByRole('button', { name: 'Pay' }));
  expect(onPay).toHaveBeenCalledWith(9_004);
});
```

Test each screen in four states: loading, success, empty or invalid, and failed.

| Good | Bad |
| :--- | :--- |
| `getByRole('button', { name: 'Pay' })` | `getByTestId('btn-7')` first |
| `await screen.findByText(...)` | `setTimeout` |
| Money as whole cents, checked with `Number.isSafeInteger` | `0.1 + 0.2` |
| Checks what the user sees | Large snapshots nobody reads |

`render` and `fireEvent` return promises since version 14 of the library: always `await` them.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Tested here:** Node.js 22, React Native 0.89, React 19 and Jest 30, on Linux without a phone. Versions were checked on npm.
