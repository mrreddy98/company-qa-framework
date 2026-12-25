# Performance test plan

Fill this in **before** you run a tool. A test without a target gives you numbers, not an answer. Scripts and commands: [load testing](../non_functional/load/README.md).

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. The question

Write one sentence: "Can `[system]` handle `[peak]` while `[action]` stays under `[time]`?"

> Example: can checkout handle 10 orders per second while p95 stays under 600 ms?

## 2. Work out the load

| Step | Example | Yours |
| :--- | :--- | :--- |
| Busiest hour, from your own logs | 36,000 orders | |
| Per second (÷ 3600) | 10 orders/s | |
| Safety margin for growth | × 1.5 = 15 orders/s | |
| Time one user spends on the flow, including thinking | 30 s | |
| Users at the same time = per second × seconds | 15 × 30 = 450 | |

No logs yet? Write down your guess, mark it as a guess, and check it after launch.

## 3. Targets, agreed before the test

| Action | p95 | p99 | Errors | Agreed by |
| :--- | :--- | :--- | :--- | :--- |
| `[Create order]` | `[< 600 ms]` | `[< 1200 ms]` | `[< 1%]` | `[product owner]` |
| | | | | |

## 4. Ready to start?

- [ ] Environment is like production; differences are written down
- [ ] Database has production-like row counts (synthetic data)
- [ ] Third parties are stubbed, or they agreed to the test
- [ ] Monitoring shows CPU, memory, database pool and queue length
- [ ] The people who run the environment know the time and how to stop the test
- [ ] Load comes from a machine with spare CPU, and users have varied data

## 5. Runs

| # | Run | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **Smoke:** 5 users, 1 minute | Script works, no errors | Summary | `[ ]` |
| 2 | **Load:** peak load, 30 minutes | All targets met | Report, server graphs | `[ ]` |
| 3 | **Stress:** raise until it breaks | Limit is known and above peak plus margin; fails with clear errors | Load at the limit, first bottleneck | `[ ]` |
| 4 | **Spike:** normal to peak in 10 seconds | Recovers by itself; no data lost | Graph with recovery time | `[ ]` |
| 5 | **Soak:** normal load, 4 hours or more | Memory, connections and response time stay flat | Memory graph | `[ ]` |
| 6 | **Slow dependency** during load | Timeouts work; other features stay up | Graph, logs | `[ ]` |
| 7 | **Data check** after run 2 | Orders created = successful responses; no duplicates | Both counts | `[ ]` |

Run each important test three times. If the results differ a lot, fix the environment before you trust them.

## 6. Result

| Question | Answer |
| :--- | :--- |
| Were the targets met? | `[yes / no, per action]` |
| Compared with the last release? | `[+/- % p95]` |
| What gives way first? | `[for example, database connections at 28 orders/s]` |
| What do we watch in production? | `[metric and alert value]` |
| Decision and by whom? | `[pass / fix first / accept until date]` |
