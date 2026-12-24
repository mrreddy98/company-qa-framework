"""HTTP layer. It checks types and maps errors; the rules live in pricing.py."""

from typing import Annotated

import httpx2
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from orders.pricing import Line, OrderError, order_total
from orders.stock import StockUnavailable, get_stock_client, units_in_stock

# strict: "2", 2.0 and true are rejected instead of being converted to an int.
StrictInt = Annotated[int, Field(strict=True)]


class LineIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    unit_price_cents: StrictInt
    quantity: StrictInt


class OrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lines: list[LineIn]


class TotalOut(BaseModel):
    total_cents: int


class StockOut(BaseModel):
    units: int


class ErrorOut(BaseModel):
    detail: str


app = FastAPI(title="Orders")


@app.post("/orders/total", responses={400: {"model": ErrorOut}})
def post_order_total(order: OrderIn) -> TotalOut:
    lines = [Line(item.unit_price_cents, item.quantity) for item in order.lines]
    try:
        return TotalOut(total_cents=order_total(lines))
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/products/{sku}/stock", responses={503: {"model": ErrorOut}})
def get_stock(sku: str, client: Annotated[httpx2.Client, Depends(get_stock_client)]) -> StockOut:
    try:
        return StockOut(units=units_in_stock(client, sku))
    except StockUnavailable as error:
        raise HTTPException(status_code=503, detail="stock service unavailable") from error
