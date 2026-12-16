from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app import auth, orders, users, webhooks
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


class UserIn(BaseModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)


@app.post("/register", status_code=201)
def register(user: UserIn):
    try:
        return users.create_user(user.username, auth.hash_password(user.password))
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = users.get_user(form.username)
    if user is None or not auth.verify_password(form.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return {"access_token": auth.create_token(user["username"]), "token_type": "bearer"}


@app.post("/orders", status_code=201, dependencies=[Depends(auth.get_current_user)])
def create_order(order: OrderIn, background_tasks: BackgroundTasks):
    created = orders.create_order(
        order.customer, order.item, order.quantity, order.address
    )
    background_tasks.add_task(webhooks.send_webhook, "order.created", created)
    return created


@app.get("/orders", dependencies=[Depends(auth.get_current_user)])
def list_orders(status: str | None = None):
    return orders.list_orders(status)


@app.patch(
    "/orders/{order_id}/status", dependencies=[Depends(auth.get_current_user)]
)
def update_status(order_id: int, body: StatusIn, background_tasks: BackgroundTasks):
    try:
        updated = orders.update_status(order_id, body.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    background_tasks.add_task(webhooks.send_webhook, "order.status_updated", updated)
    return updated