from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app import orders
from app.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Order and Delivery API", lifespan=lifespan)


class OrderIn(BaseModel):
    customer: str
    item: str
    quantity: int = Field(gt=0)
    address: str


class StatusIn(BaseModel):
    status: str


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    return orders.create_order(order.customer, order.item, order.quantity, order.address)


@app.get("/orders")
def list_orders(status: str | None = None):
    return orders.list_orders(status)


@app.patch("/orders/{order_id}/status")
def update_status(order_id: int, body: StatusIn):
    try:
        return orders.update_status(order_id, body.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))