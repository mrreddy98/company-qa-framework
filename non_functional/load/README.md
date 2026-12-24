# Non-Functional Load & Performance Testing

Standardized **k6** and **Locust** templates for verifying availability, latency budgets, breaking points, and endurance stability across company services.

> **Safety Rule:** NEVER execute load, stress, or soak tests against production without written CAB/SRE authorization. Always target isolated `staging` or `perf` environments.

---

## 1. Suite Matrix

| Script | Engine | Purpose | Default Profile | Error Budget | Latency SLA |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`k6_smoke.js`](./k6_smoke.js) | k6 | Sanity check before larger runs | 5 VUs × 30s | `< 1.0%` | `p(95) < 500ms` |
| [`k6_load.js`](./k6_load.js) | k6 | Steady-state peak traffic model | 0 → 50 → 0 VUs (9m) | `< 1.0%` | `p(95) < 600ms`, `p(99) < 1200ms` |
| [`k6_stress.js`](./k6_stress.js) | k6 | Breaking point & recovery probe | 50 → 100 → 200 → 0 VUs (13m) | `< 5.0%` | `p(95) < 2000ms` |
| [`k6_soak.js`](./k6_soak.js) | k6 | Endurance / memory-leak detection | 30 VUs × 30m+ | `< 0.5%` | `p(95) < 600ms`, `p(99) < 1200ms` |
| [`locustfile.py`](./locustfile.py) | Locust | Python weighted-task traffic mix (6:3:1) | Configurable via CLI | `< 1.0%` | Match service SLO |

---

## 2. Running k6 Locally or in CI

```bash
# Smoke
BASE_URL=https://staging.example.com k6 run non_functional/load/k6_smoke.js

# Peak load with custom VUs and endpoint
BASE_URL=https://staging.example.com PEAK_VUS=100 LIST_PATH=/api/v1/orders \
  k6 run non_functional/load/k6_load.js

# Stress (isolated perf environment only)
BASE_URL=https://perf.example.com BASE_VUS=50 \
  k6 run non_functional/load/k6_stress.js

# Soak (override SOAK_DURATION to 2h / 4h / 12h)
BASE_URL=https://perf.example.com SOAK_VUS=30 SOAK_DURATION=2h \
  k6 run non_functional/load/k6_soak.js
```

Pass authenticated tokens **strictly via environment variables** (`AUTH_TOKEN=...`) — never hardcode tokens inside JS or Python load scripts.

---

## 3. Running Locust

Install optional dependencies (`pip install -r requirements-e2e.txt`):

```bash
# Interactive Web UI (http://localhost:8089)
locust -f non_functional/load/locustfile.py --host=https://staging.example.com

# Headless CI mode with CSV export
locust -f non_functional/load/locustfile.py \
  --host=https://staging.example.com \
  --headless -u 50 -r 5 -t 2m \
  --csv=reports/load/locust
```

---

## 4. Reporting & Analysis Checklist

- Capture server-side telemetry alongside client load metrics (CPU, RAM, GC pauses, DB pool usage, queue depth).
- Always warm up caches before recording baseline `p(95)` / `p(99)` numbers.
- Compare against the previous release baseline; flag any **> 10% regression** in `p(95)` latency or throughput before signing off on the release gate.
