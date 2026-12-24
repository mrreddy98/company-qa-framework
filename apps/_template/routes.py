"""Enumerated API routes for this application (no hardcoded URL strings in tests)."""

from enum import StrEnum


class APIRoutes(StrEnum):
    AUTH_LOGIN = "/api/v1/auth/login"
    AUTH_LOGOUT = "/api/v1/auth/logout"
    HEALTH = "/api/v1/health"
    RESOURCES = "/api/v1/resources"

    def __str__(self) -> str:
        return self.value
