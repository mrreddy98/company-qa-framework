# Test an Android app

For Kotlin or Java, with Compose or XML layouts. **Developers own these tests**; an SDET helps. Tests on a phone or emulator come from [mobile-any](../mobile-any/README.md); read that page next.

## Set up

Copy from `example/app/build.gradle.kts`: `enableUnitTestCoverage`, `testOptions` and the test dependencies. The example has no Gradle wrapper; run `gradle wrapper` once to add it.

| Test | Where | Needs a device? |
| :--- | :--- | :--- |
| Rules and calculations | `app/src/test/`, plain JUnit | No |
| Screens | `app/src/test/`, Compose test API on Robolectric | No |
| What only a real system can show | `app/src/androidTest/`, Espresso or UI Automator | Yes |
| Whole user journeys | `maestro/` | Yes |

Put as much as you can in the first two rows: they take seconds.

## Write the first screen test

```kotlin
compose.setContent { OrderSummary(lines, onPay = paid::add) }
compose.onNodeWithText("Total: 9004 cents").assertIsDisplayed()
compose.onNodeWithText("Pay").performClick()
```

Test each screen in four states: loading, success, empty or invalid, and failed. Android method names cannot contain `[P0]`, so the examples put the label in the name of a parameter; see `OrderSummaryTest`.

| Good | Bad |
| :--- | :--- |
| Finds things by text or content description | By position or internal ID |
| `compose.waitUntil { ... }` | `Thread.sleep(3000)` |
| Money as whole cents (`Long`) | `Double` |
| Rotates the screen: `StateRestorationTester` | Assumes the screen is never recreated |

**Accessibility:** add `androidx.compose.ui:ui-test-junit4-accessibility` and call `compose.enableAccessibilityChecks()` in tests that run on a device, and use TalkBack by hand with `manual_qa/accessibility_manual_checklist.md`.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Several modules:** change `app/` in the report paths to your modules in `qa.yaml`.

**Not run here:** no Android SDK was available. Google's Maven repository was not reachable, so the versions of the Android Gradle Plugin, Compose and Activity were not checked. Update them together, using Android Studio's Upgrade Assistant.
