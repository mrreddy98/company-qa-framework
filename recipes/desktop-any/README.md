# Test a desktop app

The example is an Electron app. Windows, macOS and Linux apps are covered below. **Developers own these tests**; an SDET helps.

## Electron

```bash
npm install --save-dev @playwright/test @axe-core/playwright
```

Copy from `example/`: `playwright.config.js`, `tests/app.e2e.js`, `qa.yaml` and the scripts in `package.json`. Node.js 22 already has a test runner, JUnit XML and coverage, so unit tests need nothing else.

| Test | Where | Command |
| :--- | :--- | :--- |
| Rules and calculations | `tests/*.test.js` | `npm run test:unit` |
| The real app, with accessibility checks | `tests/*.e2e.js` | `npm run test:e2e` |

```js
test('[P0] shows the discounted total', async () => {
  await window.getByLabel('Unit price in cents').fill('10005');
  await window.getByLabel('Quantity').fill('1');
  await window.getByRole('button', { name: 'Calculate' }).click();
  await expect(window.getByRole('status')).toHaveText('Total: 9004 cents');
});
```

Keep the test that a page cannot reach Node.js: with that hole, one bad web page can take over the computer.

On a Linux server without a screen, put `xvfb-run` in front of the command. In a container that runs as root, also set `QA_NO_SANDBOX=1`; never ship an app started that way.

## Native apps

Keep rules and calculations in a library without windows, and test it with your language's recipe. Then test a few journeys through the real window:

| System | Tool | Language |
| :--- | :--- | :--- |
| Windows (WPF, WinForms, WinUI) | FlaUI | C#, see [dotnet](../dotnet/README.md) |
| macOS | XCUITest | Swift, see [ios](../ios/README.md) |
| Linux (GTK) | Dogtail | Python |
| Qt | Qt Test | C++, see [cpp](../cpp/README.md) |
| Tauri | WebdriverIO | Any for the logic, see [rust](../rust/README.md) |

Name the commands in `qa.yaml`. All of these find controls through the accessibility tree, so a control that a test cannot find is often one that a screen reader cannot find either.

## Before each release, by hand

- Install, update from the previous version, and uninstall, on each supported system.
- Check that the installer is signed and no warning appears.
- Try high display scaling, two monitors, sleep and wake, no network, and a full disk.

**Tested here:** Electron 45 with Node.js 22 on Linux. Windows, macOS and the native tools in the table were not run.
