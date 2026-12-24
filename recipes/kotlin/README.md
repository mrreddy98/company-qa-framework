# Test a Kotlin backend

For Ktor, Spring Boot or plain Kotlin on the JVM. For Android, use [android](../android/README.md). **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

Copy the `plugins`, `dependencies` and `tasks.test` parts of `example/build.gradle.kts`. The example has no Gradle wrapper; run `gradle wrapper` once to add it.

| Test | Tools |
| :--- | :--- |
| Unit | JUnit; MockK to replace *other* systems (`io.mockk:mockk:1.14.11`) |
| Integration | Testcontainers for a real database |
| HTTP | Ktor `testApplication`, or Spring's `MockMvc` |

## Write the first test

```kotlin
@Test
@DisplayName("[P0] exactly at discount")
fun exactlyAtDiscount() = assertEquals(9_000, orderTotal(listOf(Line(10_000, 1))))
```

A Kotlin function name in backticks cannot contain `[` or `]`, so put the label in `@DisplayName`. `OrderTotalTest` shows a shorter way for many cases.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`Long`) | `Double` |
| `runTest { }` for coroutines | `runBlocking` with `delay` |
| `mockk<StockClient>()` for another service | `mockk` for your own data classes |
| A timeout on each HTTP client | Waiting forever for a slow service |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

## Kotest instead of JUnit

Kotest names are plain text, so labels need no annotation. Add `io.kotest:kotest-runner-junit6:6.3.0`; the commands stay the same.

```kotlin
class OrderTotalTest : FunSpec({
    test("[P0] exactly at discount") { orderTotal(listOf(Line(10_000, 1))) shouldBe 9_000 }
})
```

**Maven:** use the [java](../java/README.md) build file with `kotlin-maven-plugin`, and JaCoCo instead of Kover.

**Not run here:** Maven Central could not be reached. Release tags for Kotlin, Kover, JUnit, MockK and Kotest were checked on GitHub, not their packages.
