"""Offline self-tests for environments and the production write lock."""

import httpx
import pytest
import yaml

from core.config import HTTPClientConfig
from core.environments import ENVIRONMENTS_FILE, ProductionWriteBlocked, get_environment
from core.http.base_client import BaseClient, create_http_client

pytestmark = pytest.mark.core


def _client(env: str, sent: list[str], **options: object) -> BaseClient:
    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request.method)
        return httpx.Response(200, json={})

    config = HTTPClientConfig(url="https://api.example.com")
    return BaseClient(
        create_http_client(config, qa_env=env, transport=httpx.MockTransport(answer), **options)
    )


@pytest.mark.parametrize(
    ("name", "expected"),
    [("local", "local"), ("DEV", "dev"), ("stage", "staging"), ("production", "prod")],
)
def test_names_and_aliases(name: str, expected: str) -> None:
    assert get_environment(name).name == expected


@pytest.mark.parametrize("name", ["", "porduction", "ci"])
def test_unknown_environment_is_an_error(name: str) -> None:
    with pytest.raises(ValueError, match="Unknown QA_ENV"):
        get_environment(name)


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE"])
@pytest.mark.parametrize("env", ["prod", "production"])
def test_production_blocks_writes_before_sending(env: str, method: str) -> None:
    sent: list[str] = []
    with _client(env, sent) as client, pytest.raises(ProductionWriteBlocked):
        client.send(method, "/orders/1")
    assert sent == []


def test_production_allows_reads_and_only_the_exact_login_path() -> None:
    sent: list[str] = []
    with _client("prod", sent, allowed_post_paths=["/login"]) as client:
        client.get("/health")
        client.post("/login", json={})
        with pytest.raises(ProductionWriteBlocked):
            client.post("/login/reset", json={})
        with pytest.raises(ProductionWriteBlocked):
            client.delete("/login")
    assert sent == ["GET", "POST"]


@pytest.mark.parametrize("env", ["local", "dev", "stage"])
def test_other_environments_allow_writes(env: str) -> None:
    sent: list[str] = []
    with _client(env, sent) as client:
        client.post("/orders", json={})
    assert sent == ["POST"]


def test_environment_file_uses_only_rulebook_categories() -> None:
    rulebook = yaml.safe_load(ENVIRONMENTS_FILE.with_name("rulebook.yaml").read_text("utf-8"))
    spec = yaml.safe_load(ENVIRONMENTS_FILE.read_text("utf-8"))["environments"]
    assert list(spec) == ["local", "dev", "staging", "prod"]
    for environment in spec.values():
        assert set(environment["allowed"]) <= set(rulebook["categories"])


def test_log_hides_query_values(monkeypatch: pytest.MonkeyPatch) -> None:
    lines: list[str] = []
    monkeypatch.setattr(
        "core.http.event_hooks.logger.info", lambda text, *args: lines.append(text % args)
    )
    with _client("local", []) as client:
        client.get("/reset", params={"token": "abc123"})
    assert len(lines) == 2
    assert all("abc123" not in line and "/reset" in line for line in lines)
