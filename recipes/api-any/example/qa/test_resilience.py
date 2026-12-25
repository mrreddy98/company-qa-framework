"""What happens when a dependency freezes or the service restarts?

The commands that break and repair things come from environment variables, so these tests
work for a service in any language. With Docker Compose they would be:

    QA_PAUSE_DEPENDENCY="docker compose pause db"
    QA_RESUME_DEPENDENCY="docker compose unpause db"
    QA_RESTART_APP="docker compose restart api"
"""

import os
import shlex
import subprocess
import time

import httpx
import pytest
from orders_client import OrdersClient, assert_matches_contract

from core.assertions.security import assert_no_sensitive_data_leak
from core.config import FrameworkSettings
from core.environments import get_environment

pytestmark = [pytest.mark.resilience, pytest.mark.p1]

SLOWEST_ACCEPTABLE_ERROR_S = 5.0
SLOWEST_ACCEPTABLE_RECOVERY_S = 30.0


def run_command_from(variable: str) -> None:
    command = os.environ.get(variable)
    if not command:
        pytest.fail(f"Set {variable}; the top of this file shows an example")
    subprocess.run(shlex.split(command), check=True, timeout=60)


def wait_until_order_can_be_read(api: OrdersClient) -> None:
    deadline = time.monotonic() + SLOWEST_ACCEPTABLE_RECOVERY_S
    while time.monotonic() < deadline:
        try:
            if api.ready().status_code == 200 and api.order(1).status_code == 200:
                return
        except httpx.TransportError:
            pass  # still starting
        time.sleep(0.2)
    pytest.fail(f"no recovery within {SLOWEST_ACCEPTABLE_RECOVERY_S:.0f} seconds")


@pytest.fixture(autouse=True)
def _never_in_production() -> None:
    if not get_environment(FrameworkSettings().qa_env).writes:
        pytest.fail("Resilience tests break things on purpose and must not run here")


def test_frozen_dependency_gives_a_quick_clear_error_and_recovers(api: OrdersClient) -> None:
    run_command_from("QA_PAUSE_DEPENDENCY")
    try:
        start = time.monotonic()
        response = api.order(1)
        seconds = time.monotonic() - start
    finally:
        run_command_from("QA_RESUME_DEPENDENCY")

    assert response.status_code == 503
    assert seconds < SLOWEST_ACCEPTABLE_ERROR_S
    assert_matches_contract(response)
    assert_no_sensitive_data_leak(response.text)
    wait_until_order_can_be_read(api)


def test_ready_again_after_a_restart(api: OrdersClient) -> None:
    run_command_from("QA_RESTART_APP")

    wait_until_order_can_be_read(api)
