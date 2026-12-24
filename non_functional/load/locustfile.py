"""Generic Locust load test template with weighted user behaviors.

Run against staging (NEVER target production without written authorization):
    locust -f non_functional/load/locustfile.py --host=https://staging.example.com

Headless CI example (50 users, spawn 5/s, 2 minutes, CSV export):
    locust -f non_functional/load/locustfile.py \
        --host=https://staging.example.com \
        --headless -u 50 -r 5 -t 2m \
        --csv=reports/load/locust

Key Metrics to Monitor in Locust / APM:
    - RPS (Requests/sec): Sustained throughput vs target SLA.
    - p50 / p95 / p99 Latency (ms): Watch tail latency (p99) for lock/DB contention.
    - Failure Rate (%): Gate threshold typically < 1.0% for load tests.
    - CPU / Memory / DB Connection Pool: Correlate server saturation & leaks.
    - Rate Limiting (HTTP 429): Expected under stress; verify graceful recovery.
"""

from __future__ import annotations

import os

from locust import HttpUser, between, task


class PlatformUser(HttpUser):
    """Weighted synthetic traffic mix modeling read-heavy enterprise APIs."""

    wait_time = between(1, 3)

    def on_start(self) -> None:
        """Optionally attach Bearer token injected via AUTH_TOKEN env var."""
        token = os.getenv("AUTH_TOKEN", "").strip()
        if token:
            self.client.headers.update({"Authorization": f"Bearer {token}"})

    @task(6)
    def health_check(self) -> None:
        """High-weight baseline liveness probe."""
        path = os.getenv("HEALTH_PATH", "/api/v1/health")
        self.client.get(path, name="GET /health")

    @task(3)
    def list_primary_resource(self) -> None:
        """Medium-weight read/list workload (override LIST_PATH per app)."""
        path = os.getenv("LIST_PATH", "/api/v1/items")
        with self.client.get(path, name="GET /items", catch_response=True) as resp:
            # Accept 401 when running unauthenticated template smoke runs.
            if resp.status_code in (200, 401):
                resp.success()
            else:
                resp.failure(f"Unexpected status: {resp.status_code}")

    @task(1)
    def fetch_metadata_or_status(self) -> None:
        """Low-weight secondary read workload (override META_PATH per app)."""
        path = os.getenv("META_PATH", "/api/v1/status")
        with self.client.get(path, name="GET /status", catch_response=True) as resp:
            if resp.status_code in (200, 401, 404):
                resp.success()
            else:
                resp.failure(f"Unexpected status: {resp.status_code}")
