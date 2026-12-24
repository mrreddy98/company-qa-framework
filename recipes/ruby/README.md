# Test a Ruby app

For Rails, Sinatra or plain Ruby. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

Copy the `:test` and `:development` groups from `example/Gemfile`, `.rspec`, `.rubocop.yml`, and the SimpleCov lines at the top of `spec/spec_helper.rb`. Run `bundle install`, commit `Gemfile.lock`, and add `reports/` to `.gitignore`.

| Test | Where |
| :--- | :--- |
| Unit | `spec/`, same folders as `lib/` or `app/` |
| Integration, through HTTP and a real test database | `spec/requests/` |

## Write the first test

```ruby
it "[P0] gives 10 percent off exactly at the limit" do
  line = OrderTotal::Line.new(10_000, 1)
  expect(OrderTotal.call([line])).to eq(9_000)
end
```

`spec/order_total_spec.rb` puts many cases in one table, including bad input.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`Integer`) or `BigDecimal` | `Float` |
| `raise_error(OrderError, /quantity/)` | `raise_error` alone: a typo in the test also passes |
| Creates its own data in the test | Needs the previous test to run first |
| `open_timeout` and `read_timeout` on HTTP calls | The default of 60 seconds |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Minitest** is fine too: add `minitest-reporters` with its JUnit reporter, and name the command in `qa.yaml`.

**Tested here:** Ruby 3.3 on Linux with RSpec 3.13.2, rspec_junit_formatter 0.8.0, SimpleCov 1.3.3 and simplecov-cobertura 4.0.0. RubyGems could not be reached: these came from their Git tags, so `bundle install`, the lock file and RuboCop are unproven.
