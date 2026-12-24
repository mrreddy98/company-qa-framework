"""Typed domain API client template extending `core.http.base_client.BaseClient`."""

from __future__ import annotations

import allure
from httpx import Response

from apps._template.routes import APIRoutes
from apps._template.schemas import (
    CreateResourceSchema,
    LoginRequestSchema,
    ResourceSchema,
    TokenResponseSchema,
)
from core.config import HTTPClientConfig
from core.http.base_client import BaseClient, create_http_client


class TemplateAppClient(BaseClient):
    """Replace with your application's API client name."""

    @allure.step("Health check")
    def health_api(self) -> Response:
        return self.get(APIRoutes.HEALTH)

    @allure.step("Sign in as {payload.email}")
    def login_api(self, payload: LoginRequestSchema) -> Response:
        return self.post(APIRoutes.AUTH_LOGIN, json=payload.model_dump(mode="json"))

    def login(self, email: str, password: str) -> TokenResponseSchema:
        response = self.login_api(LoginRequestSchema(email=email, password=password))
        response.raise_for_status()
        tokens = TokenResponseSchema.model_validate_json(response.text)
        self.set_bearer_token(tokens.access_token)
        return tokens

    @allure.step("List resources")
    def list_resources_api(self) -> Response:
        return self.get(APIRoutes.RESOURCES)

    @allure.step("Create resource")
    def create_resource_api(self, payload: CreateResourceSchema) -> Response:
        return self.post(APIRoutes.RESOURCES, json=payload.model_dump(mode="json", by_alias=True))

    @allure.step("Get resource {resource_id}")
    def get_resource_api(self, resource_id: str | int) -> Response:
        return self.get(f"{APIRoutes.RESOURCES}/{resource_id}")

    @allure.step("Delete resource {resource_id}")
    def delete_resource_api(self, resource_id: str | int) -> Response:
        return self.delete(f"{APIRoutes.RESOURCES}/{resource_id}")

    def create_resource(self, payload: CreateResourceSchema) -> ResourceSchema:
        response = self.create_resource_api(payload)
        response.raise_for_status()
        return ResourceSchema.model_validate_json(response.text)


def build_template_client(config: HTTPClientConfig) -> TemplateAppClient:
    return TemplateAppClient(client=create_http_client(config))
