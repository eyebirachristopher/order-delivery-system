# Order and Delivery System

Stage 3: CLI + PostgreSQL + FastAPI with JWT authentication.

## Setup
python -m venv .venv
.venv\Scripts\activate
python -m pip install pytest "psycopg[binary]" python-dotenv fastapi uvicorn httpx pyjwt python-multipart

## Database
Create two PostgreSQL databases (orders_db, orders_test_db) and a .env file with:
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_db
TEST_DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_test_db
SECRET_KEY=<random string from: python -c "import secrets; print(secrets.token_hex(32))">

## Run the API
python -m uvicorn app.main:app --reload
Docs: http://127.0.0.1:8000/docs

## Endpoints
POST /register - create a user
POST /login - get an access token
POST /orders - create an order (token required)
GET /orders - list orders, optional ?status= (token required)
PATCH /orders/{id}/status - update status (token required)

## CLI
python -m app.cli create <customer> <item> <quantity> <address>
python -m app.cli update <order_id> <status>
python -m app.cli list [--status <status>]

Statuses: pending, packed, dispatched, delivered, cancelled

## Tests
python -m pytest