# Performance engineering

**Mission:** prove the app is fast enough at peak, and that it recovers when a part fails.

**Owns:** `performance`, `resilience`.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Loading, interaction and layout stability on a mid-range phone, not your laptop ([budgets](../../non_functional/accessibility/README.md#2-core-web-vitals--lighthouse-budgets-reference)) |
| PWA | First visit against repeat visit; size of the offline cache; slow network is often worse than none |
| Mobile | Cold start, scrolling, memory after 20 minutes of use, battery |
| API | p95 and p99 latency at peak load, error rate, database pool, behaviour when a dependency is slow |

Plan with the [performance test plan](../../manual_qa/performance_test_plan.md). Run with the [load scripts](../../non_functional/load/README.md).

## Resilience in four tests

Do each one in a test environment, with one user action running:

1. Make a dependency slow (add 10 seconds). You want a timeout and a clear message, not a frozen app.
2. Make it return 500. You want a limited number of retries with growing pauses.
3. Restart the service in the middle of a request. You want no half-saved order.
4. Bring it back. You want recovery with no manual step.

## What a senior sees that juniors miss

- **Averages hide pain.** 95 requests at 100 ms and 5 at 10 s average 595 ms, yet one user in twenty waits 10 seconds. Use percentiles.
- **An empty database is always fast.** Load realistic row counts first.
- **The load tool can be the bottleneck.** Check its CPU before blaming the server.
- **Retries multiply load.** Three layers with three attempts each can turn one call into 27.
- **Slow is worse than down.** A dead service fails fast. A slow one holds every connection.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Expected peak traffic, response time targets, production-like environment, data volume | Result against target, comparison with last release, the first bottleneck found |

## Exit criteria

- [ ] Targets were agreed **before** the test and are met at peak load.
- [ ] No unexplained slowdown against the last release.
- [ ] Each critical dependency was tested slow and failing.

## Handoffs

- From product: expected peak. If nobody knows, use the highest hour in your own logs.
- To [release](release.md): report link and any limit to monitor.
- To developers: one named bottleneck with its evidence, not "it is slow".
