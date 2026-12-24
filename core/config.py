"""Typed, multi-environment configuration powered by pydantic-settings.

Never commit a real `.env` file. Copy `.env.example` -> `.env` locally or inject
environment variables via GitHub Actions Secrets / Vault in CI/CD.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class HTTPClientConfig(BaseModel):
    """Connection config for one application's HTTP API."""

    url: HttpUrl
    timeout: float = Field(default=15.0, gt=0)

    @property
    def client_url(self) -> str:
        return str(self.url).rstrip("/")


class WebAppConfig(BaseModel):
    """Connection config for one application's web frontend."""

    url: HttpUrl

    @property
    def base_url(self) -> str:
        return str(self.url).rstrip("/")


class FrameworkSettings(BaseSettings):
    """Global settings shared by all applications in the QA monorepo."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    qa_env: str = "local"
    qa_seed: int = 20261224
    qa_log_level: str = "INFO"
    qa_artifacts_dir: Path = Path("reports")

    # Playwright UI defaults
    pw_headless: bool = True
    pw_browser: str = "chromium"
    pw_viewport_width: int = 1440
    pw_viewport_height: int = 900
    pw_trace_on_failure: bool = True
    pw_screenshot_on_failure: bool = True

    # Default app connection slots (apps can subclass FrameworkSettings to add more)
    app_api: HTTPClientConfig | None = None
    app_web: WebAppConfig | None = None
    app_admin_email: str | None = None
    app_admin_password: str | None = None
