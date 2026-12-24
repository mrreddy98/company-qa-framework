"""Pydantic v2 API request/response contracts (use Decimal for currency/quantities)."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class LoginRequestSchema(BaseModel):
    email: str
    password: str


class TokenResponseSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CreateResourceSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., min_length=1, max_length=150)
    amount: Decimal = Field(..., ge=Decimal("0.00"))


class ResourceSchema(CreateResourceSchema):
    id: str | int
