"""Blueprint API test showing AAA + schema contract + teardown.

Skip automatically until you copy `_template/` to a real app directory and configure `.env`.
"""

from decimal import Decimal
from http import HTTPStatus

import allure
import pytest

from apps._template.assertions import assert_resource_created
from apps._template.client import build_template_client
from apps._template.schemas import CreateResourceSchema, ResourceSchema
from core.assertions.base import assert_status_code
from core.assertions.schema import validate_json_schema
from core.config import FrameworkSettings
from core.fakers import unique_run_tag


@pytest.mark.api
@pytest.mark.regression
def test_resource_crud_lifecycle(settings: FrameworkSettings) -> None:
    if not settings.app_api:
        pytest.skip("Set APP_API__URL in .env to run template API test against a live app")

    client = build_template_client(settings.app_api)
    try:
        if settings.app_admin_email and settings.app_admin_password:
            client.login(settings.app_admin_email, settings.app_admin_password)

        with allure.step("Create resource"):
            payload = CreateResourceSchema(name=unique_run_tag("res"), amount=Decimal("125.50"))
            create_res = client.create_resource_api(payload)
            assert_status_code(create_res.status_code, HTTPStatus.CREATED)
            created = ResourceSchema.model_validate_json(create_res.text)
            assert_resource_created(created, payload)
            validate_json_schema(create_res.json(), ResourceSchema.model_json_schema())

        with allure.step("Delete resource (teardown)"):
            del_res = client.delete_resource_api(created.id)
            assert_status_code(del_res.status_code, HTTPStatus.OK)
    finally:
        client.close()
