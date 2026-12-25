# Test C and C++ code

The example is a C function tested with GoogleTest, so it shows both languages. **Developers own these tests**; an SDET helps. If it is a network service, also read [api-any](../api-any/README.md).

## Set up

You need CMake 3.24 or newer, a compiler, and `pip install gcovr`. Copy from `example/CMakeLists.txt` the `SANITIZE` and `COVERAGE` options and everything from `include(FetchContent)` down. GoogleTest is downloaded with a checksum.

| Test | Where |
| :--- | :--- |
| Unit and integration | `tests/*_test.cpp` |
| Memory errors and undefined behaviour | The same tests, built with `-DSANITIZE=ON` |

## Write the first test

```cpp
TEST(P0_OrderTotal, ExactlyAtDiscount) { EXPECT_EQ(total_of({{10000, 1}}), 9000); }
```

GoogleTest names allow only letters, digits and `_`, so start the first name with `P0_` or `P1_`. `CMakeLists.txt` turns that into the `[P0]` label that the gate reads.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`int64_t`) | `double` |
| Tests both sides of each limit, and empty input | Only the normal case |
| Checks that an error leaves the output unchanged | Checks only the return code |
| Runs with sanitizers on every pull request | "It passed on my machine" with a hidden buffer overflow |

To test a C header from C++, wrap its functions in `extern "C"`, as `src/order_total.h` does.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

## Good to know

- **Visual Studio:** MSVC has no UBSan or gcov. Use `/fsanitize=address` and OpenCppCoverage, which writes Cobertura, through `qa.yaml`.
- **Threads:** build a second time with `-fsanitize=thread`; it cannot be combined with AddressSanitizer.
- **Embedded:** run the logic tests on your computer, and only the hardware tests on the device.
- **Meson, Bazel, Catch2:** all write JUnit XML. Name the commands in `qa.yaml`.
- **Tested here:** GCC 13.3, CMake 3.28, GoogleTest 1.18 and gcovr 8.9 on Linux. Clang, macOS and Windows were not run.
