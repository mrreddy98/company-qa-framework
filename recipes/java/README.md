# Test a Java app

For Spring Boot, Quarkus, Micronaut or plain Java. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

Copy the four plugins and two test dependencies from `example/pom.xml`. JUnit 6 needs Java 17; on Java 8 to 16 use JUnit 5.14, the tests stay the same.

| Test | Class name | Tools |
| :--- | :--- | :--- |
| Unit | `OrderTotalTest` | JUnit, AssertJ, and Mockito to replace *other* systems |
| Integration | `OrderRepositoryIT` | Testcontainers for a real database |
| HTTP | `OrderApiIT` | REST Assured, or Spring's `MockMvc` |

Add these only when you need them, all with `<scope>test</scope>`: `org.mockito:mockito-junit-jupiter:5.25.0`, `io.rest-assured:rest-assured:7.0.1`, `org.testcontainers:testcontainers-junit-jupiter:2.0.5`. Spring Boot already manages most versions: then leave the version out.

## Write the first test

```java
@Test
@DisplayName("[P0] exactly at discount")
void exactlyAtDiscount() {
    assertThat(OrderTotal.of(List.of(new Line(10_000, 1)))).isEqualTo(9_000);
}
```

The gate reads `[P0]` from the display name. `OrderTotalTest` shows the same with a table of cases, including bad input.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`long`), or `BigDecimal` from a string | `double`, or `new BigDecimal(0.1)` |
| The same database product as production | H2 instead of PostgreSQL |
| `@WebMvcTest` for one controller | `@SpringBootTest` for every small test |
| A timeout on each HTTP client | The default, which may wait forever |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

## Gradle

Use the `java`, `jacoco` and, for Spring, `org.springframework.boot` plugins, then replace the Maven commands in a `qa.yaml` next to the build file:

```yaml
commands:
  static: {tool: javac, run: ./gradlew compileTestJava}
  unit: {tool: JUnit, run: ./gradlew test jacocoTestReport}
  integration: {tool: JUnit, run: ./gradlew test jacocoTestReport}
reports:
  junit: [build/test-results/**/*.xml]
  coverage: {format: jacoco, path: build/reports/jacoco/test/jacocoTestReport.xml}
```

In `build.gradle.kts`, set `tasks.test { useJUnitPlatform() }` and `tasks.jacocoTestReport { dependsOn(tasks.test); reports { xml.required = true } }`.

## Kotlin and Spring Boot

Kotlin code: use the [kotlin](../kotlin/README.md) recipe. With Spring Boot, `MockkBean` from `com.ninja-squad:springmockk` replaces `@MockitoBean`. Several Maven modules: put a `qa.yaml` with `recipes: [java]` in the root, so that commands run once for the whole build.

**Not run here:** Maven Central could not be reached. The main code compiled with Java 21 for Java 17 without warnings and gave the expected totals, but the tests, the build file and the reports are unproven. Release tags for JUnit, AssertJ, Mockito, REST Assured, Testcontainers, JaCoCo and Surefire were checked on GitHub; `maven-compiler-plugin` and `springmockk` were not checked.
