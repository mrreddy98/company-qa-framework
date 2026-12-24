# Test a Go app

For services, command-line tools and libraries. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

Nothing to install: `testing` is part of Go. Add `reports/` to `.gitignore`. The report tools run through `go run tool@version` and do not enter your `go.mod`.

| Test | Where | Command |
| :--- | :--- | :--- |
| Unit | `pricing_test.go`, next to `pricing.go` | `go test ./...` |
| Integration | `*_integration_test.go`, for example with `httptest.NewServer` or a real test database | `go test ./...` |
| Fuzz: Go invents the inputs | `FuzzXxx` in the same files | `go test -fuzz=FuzzOrderTotal -fuzztime=30s ./pricing` |

## Write the first test

```go
func TestOrderTotal(t *testing.T) {
	tests := []struct {
		name  string
		lines []Line
		want  int64
	}{
		{"[P0] exactly at discount", []Line{{10_000, 1}}, 9_000},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := OrderTotal(tt.lines)
			if err != nil || got != tt.want {
				t.Errorf("got %d, %v; want %d", got, err, tt.want)
			}
		})
	}
}
```

Add one row for each edge (just below, at, above a limit) and a second table for bad input. The `[P0]` in the name tells the gate how important the test is.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`int64`) | `float64` |
| `errors.Is(err, ErrQuantity)` | Comparing error text |
| `-race`, as in this recipe | Ignoring a data race because the test passed |
| `http.Client{Timeout: 2 * time.Second}` | `http.Get`, which waits forever |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Tested here:** Go 1.27 on Linux: tests, race detector, fuzzing, JUnit XML and coverage. The Go module proxy could not be reached, so JUnit XML came from gotestsum 1.8.2 (Ubuntu package) instead of 1.13.0, and gocover-cobertura 1.6.0 was built from its Git tag. The two `go run` commands themselves were not run.
