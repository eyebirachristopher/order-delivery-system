# Order and Delivery System

## Live demo
https://order-delivery-api.onrender.com/docs

Hosted on Render's free tier, so the first request after idle can take about a minute.
The demo database is recreated periodically, so data may be reset.

Stage 5: CLI + PostgreSQL + FastAPI with JWT authentication + webhooks with retries + Docker.

## Setup
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt

## Database
Create two PostgreSQL databases (orders_db, orders_test_db) and a .env file with:
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_db
TEST_DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_test_db
SECRET_KEY=<random string from: python -c "import secrets; print(secrets.token_hex(32))">
WEBHOOK_URL=<optional: URL that receives order notifications>
DB_PASSWORD=<password for the Docker database>

## Run the API
python -m uvicorn app.main:app --reload
Docs: http://127.0.0.1:8000/docs

## Run with Docker
docker compose up --build
Docs: http://127.0.0.1:8000/docs

## Endpoints
POST /register - create a user
POST /login - get an access token
POST /orders - create an order (token required)
GET /orders - list orders, optional ?status= (token required)
PATCH /orders/{id}/status - update status (token required)

## Webhooks
If WEBHOOK_URL is set, the API sends a POST request with {"event": ..., "data": ...}
when an order is created (order.created) or its status changes (order.status_updated).
Failed deliveries are retried up to 3 times with increasing delays.

## CLI
python -m app.cli create <customer> <item> <quantity> <address>
python -m app.cli update <order_id> <status>
python -m app.cli list [--status <status>]

Statuses: pending, packed, dispatched, delivered, cancelled

## Tests
python -m pytest