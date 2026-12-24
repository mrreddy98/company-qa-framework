# Test a Rust app

For services, command-line tools and libraries. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

```bash
rustup component add clippy llvm-tools rustfmt
cargo install --locked cargo-nextest cargo-llvm-cov
cargo add --dev libtest-mimic proptest
```

Copy from `example/`: `.config/nextest.toml` and the `[[test]]` part of `Cargo.toml`. Commit `Cargo.lock`, for libraries too. Add `reports/` to `.gitignore`.

| Test | Where |
| :--- | :--- |
| Unit test of private code | `#[cfg(test)] mod tests` in the same file |
| Tests of the public functions, with a `[P0]` label | `tests/order_total.rs` |
| Property: proptest invents the inputs | `tests/properties.rs` |

## Write the first test

A Rust function name cannot contain `[P0]`. For tests that need a priority, `libtest-mimic` accepts a plain-text name:

```rust
case("[P0] exactly at discount", &[(10_000, 1)], Ok(9_000)),
case("[P1] quantity zero", &[(100, 0)], Err(Quantity)),
```

`tests/order_total.rs` shows the small `case` function behind this. Normal `#[test]` functions still work; the gate counts them as P2.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`i64`) | `f64` |
| Returns `Result` and tests each error | `unwrap()` in the code under test |
| Clippy with `-D warnings` | `#[allow(...)]` without a reason |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Tested here:** Rust 1.100 on Linux: Clippy, all tests and JUnit XML through cargo-nextest 0.9.154. **Coverage was not run**, because the `llvm-tools` component could not be downloaded, so the recipe is marked `verified: false`.
