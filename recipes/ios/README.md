# Test an iPhone or iPad app

For Swift, with SwiftUI or UIKit. You need a Mac. **Developers own these tests**; an SDET helps. Tests on a phone or emulator come from [mobile-any](../mobile-any/README.md); read that page next.

## Set up

Move rules and calculations into a local Swift package, as in `example/`. Its tests run in seconds without a simulator. For the JUnit report of the app itself, run `brew install xcresultparser`.

| Test | Where | Command |
| :--- | :--- | :--- |
| Rules and calculations | `Tests/` in the package | `swift test` |
| Screens | The app's UI test target, XCUITest | `xcodebuild test`; set `IOS_SCHEME` and `IOS_DESTINATION` |
| Whole user journeys | `maestro/` | See mobile-any |

`IOS_DESTINATION` is for example `platform=iOS Simulator,name=iPhone 17`.

## Write the first test

```swift
@Test func `[P0] exactly at discount`() throws {
  #expect(try orderTotal([Line(10_000, 1)]) == 9_000)
}
```

The JUnit report contains the function name, not the display name in `@Test("...")`. Swift 6.2 allows any text between backticks, so the `[P0]` label goes there. In XCTest and older Swift this is not possible: such tests count as P2.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`Int`) or `Decimal` | `Double` |
| `button.waitForExistence(timeout: 5)` | `sleep(3)` |
| Finds elements by accessibility label | By position in the view tree |
| `#expect(throws: OrderError.quantity)` | Tests only the normal case |

**Accessibility:** add `try app.performAccessibilityAudit()` to a UI test of each screen, and use VoiceOver by hand with `manual_qa/accessibility_manual_checklist.md`.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**App without a package:** use `xcodebuild test -enableCodeCoverage YES` for `unit` too, and `xcresultparser --output-format cobertura --coverage` for coverage, through `qa.yaml`. The scan for vulnerable packages needs `brew install trivy`.

**Tested on GitHub runners:** the Swift package on macOS 26 with the Swift version that comes with it: format, unit tests, JUnit XML and coverage. No simulator or phone was used. `ci.yml` runs only `static` and `unit`.
