# Test a Flutter app

One set of tests for Android, iOS, web and desktop. **Developers own these tests**; an SDET helps. Tests on a phone or emulator come from [mobile-any](../mobile-any/README.md); read that page next.

## Set up

`flutter_test` is already in a new project. For the JUnit report, run once:

```bash
dart pub global activate junitreport 2.0.2
```

Copy `example/qa.yaml`, so that the `android/` and `ios/` folders are not planned as separate apps. Commit `pubspec.lock`, and add `reports/` to `.gitignore`.

| Test | Where | Needs a device? |
| :--- | :--- | :--- |
| Rules and calculations | `test/order_total_test.dart` | No |
| Widgets | `test/order_summary_test.dart` | No |
| Whole user journeys | `maestro/`, or `integration_test/` | Yes |

## Write the first widget test

```dart
testWidgets('[P0] pays the discounted total', (tester) async {
  final paid = await show(tester, const [Line(10005, 1)]);
  await tester.tap(find.text('Pay'));
  expect(paid, [9004]);
});
```

Test each screen in four states: loading, success, empty or invalid, and failed.

| Good | Bad |
| :--- | :--- |
| Finds widgets by text or label | By type and position: `find.byType(Text).at(3)` |
| `await tester.pumpAndSettle()` | `await Future.delayed(...)` |
| Money as whole cents (`int`) | `double` |
| Checks tap size, labels and contrast with `meetsGuideline` | Leaves accessibility to the end |

Screenshots (`matchesGoldenFile`) depend on fonts: create and compare them on the same system as CI.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Tested on GitHub runners:** Flutter 3.50.4: format, analysis, unit and widget tests, JUnit XML and coverage. No phone or emulator was used. `junitreport` has had no release for a long time. If it stops working, replace it in `qa.yaml` with another converter for `reports/tests.json`.
