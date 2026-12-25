# Test any mobile app on a device

For Android, iOS, Flutter, React Native or a web view. The tests only see the screen, so the language does not matter. **Developers own these tests**; an SDET helps.

## Set up

1. Install [Maestro](https://docs.maestro.dev) (needs Java 17 or newer). Version 2.14.0 was used here.
2. Start an emulator or simulator and install your app.
3. Copy `example/maestro/` to your app.

```bash
export MAESTRO_APP_ID=com.example.orders.dev   # ID of the installed build
maestro test maestro/order.yaml
```

`maestro check-syntax maestro/order.yaml` finds typing errors without a device.

## Write the first test

```yaml
appId: ${MAESTRO_APP_ID}
name: "[P0] shows the discounted total"
tags: [e2e]
---
- launchApp:
    clearState: true
- tapOn: "Quantity"
- inputText: "1"
- tapOn: "Calculate"
- assertVisible: "Total: 9004 cents"
```

Always set `name`: the gate reads `[P0]` from it. Test 5 to 10 important journeys here, and everything else in fast tests without a device.

| Good | Bad |
| :--- | :--- |
| `tapOn: "Calculate"` | `tapOn: {point: "50%,80%"}`: breaks on other screens |
| `assertVisible`: waits as needed | A fixed pause |
| `clearState: true` | Needs the previous test to run first |

## Local, dev, stage, production

The tests stay the same. Only `QA_ENV` and `MAESTRO_APP_ID` change: install the build that talks to that environment. Production runs only flows tagged `prod-safe`, which must not change anything. Maestro cannot block writes, so also use a test account that can only read.

```yaml
# qa.yaml
environments:
  prod:
    commands:
      e2e: {tool: Maestro, run: maestro test --include-tags prod-safe --format junit --output reports/junit/smoke.xml maestro}
```

## When to use Appium instead

Use Appium when you need a device cloud that has no Maestro, more than one app in a test, or hardware such as biometrics and Bluetooth. It works with pytest and this framework's `core/`; name the command in `qa.yaml`.

## By hand

Real devices show what an emulator hides: use `manual_qa/mobile_device_checklist.md` and `manual_qa/compatibility_matrix.md` before each release. Test at least the oldest system version you support, the newest one, and a cheap phone.

**Not run here:** no device or emulator was available. All flows passed the syntax check of Maestro 2.14.0.
