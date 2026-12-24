# Test a .NET app

For ASP.NET Core, console apps and libraries in C# or F#. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

Copy `example/global.json` and the package references from `example/tests/Orders.Tests.csproj`. Commit `packages.lock.json` after the first restore, and add `bin/`, `obj/` and `reports/` to `.gitignore`. A solution file (`.sln` or `.slnx`) in the root is needed to detect the app.

| Test | Tools |
| :--- | :--- |
| Unit | xUnit |
| Integration, whole app in memory | `WebApplicationFactory` from `Microsoft.AspNetCore.Mvc.Testing` |
| Integration, real database | Testcontainers |

## Write the first test

```csharp
[Fact(DisplayName = "[P0] exactly at discount")]
public void Exactly_at_discount() => Assert.Equal(9_000, OrderTotal.Of([new Line(10_000, 1)]));
```

The gate reads `[P0]` from the display name. `OrderTotalTests.cs` shows the same with a table of cases, including bad input.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`long`) or `decimal` | `double` |
| The same database product as production | The EF Core in-memory provider |
| `HttpClient.Timeout` set to a few seconds | The default of 100 seconds |
| `await` all the way | `.Result` or `.Wait()` |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**NUnit or MSTest:** name the command in `qa.yaml` and add a JUnit XML logger, such as `JunitXml.TestLogger`.

**Not run here:** no .NET SDK was available. The options for JUnit XML and coverage come from the source of xUnit 4.0.4 and the documentation of Coverlet 10.1.1; both release tags were checked on GitHub, not on NuGet.
