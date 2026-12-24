# Test data and data quality

**Mission:** correct data in production, safe data in tests.

**Owns:** `data_quality`. Also supplies test data to every other department.

## What to check

| App | Focus |
| :--- | :--- |
| Web and PWA | Numbers on screen match the source; exports match the page; locally stored data survives an update |
| Mobile | Offline edits sync once, in the right order; conflicts have a rule |
| API | Migrations keep every row; totals match their lines; times stored in UTC |
| Data, ML and LLM | Schema, freshness, completeness, model quality by group: see the [data, ML and LLM guide](../reference/DATA_ML_LLM_TESTING.md) |

Rules for test data are in the [test data policy](../qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md). The short version: synthetic only, seeded, unique per run.

## Five checks for any important table

| Check | Example on an orders table |
| :--- | :--- |
| Unique | No `order_id` appears twice |
| Complete | `customer_id` is never null |
| Valid | `status` is one of the allowed values |
| Consistent | `total` equals the sum of the lines minus the discount |
| Fresh | The newest row is less than an hour old |

## What a senior sees that juniors miss

- **Row counts match, values do not.** Compare sums and samples too.
- **Null, zero and empty are three different answers.** So is "unknown".
- **Money in floats.** `0.1 + 0.2` is not `0.3`. Use decimals or whole cents.
- **Midnight and month end.** The same order can fall on two dates in two time zones.
- **Masked production data is still risky.** Names hide in free-text notes.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Schemas, business rules, expected volumes, data owners | Seed scripts, data checks in the pipeline, quality report |

## Exit criteria

- [ ] Critical tables pass the five checks on every run.
- [ ] Each migration was rehearsed on production-like volume, including the way back.
- [ ] No real personal data in tests, tickets or logs.

## Handoffs

- To [automation](automation.md) and [performance](performance.md): seeded data, small and large.
- From [security](security.md): classification of sensitive fields.
- To [release](release.md): migration rehearsal result.
