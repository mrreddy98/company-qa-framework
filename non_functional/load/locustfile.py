"""Generic Locust load test template.

Run against staging (NEVER production without approval):
    locust -f non_functional/load/locustfile.py --host=https://staging.example.com
"""

from locust import HttpUser, between, task


class SmokeUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def health_check(self) -> None:
        self.client.get("/api/v1/health", name="GET /health")
