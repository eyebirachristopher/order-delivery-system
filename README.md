# Order and Delivery System

Stage 2: CLI + PostgreSQL storage.

## Setup
python -m venv .venv
.venv\Scripts\activate
python -m pip install pytest "psycopg[binary]" python-dotenv

## Database
Create two PostgreSQL databases (orders_db, orders_test_db) and a .env file with:
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_db
TEST_DATABASE_URL=postgresql://postgres:<password>@localhost:5432/orders_test_db

## Usage
python -m app.cli create <customer> <item> <quantity> <address>
python -m app.cli update <order_id> <status>
python -m app.cli list [--status <status>]

Statuses: pending, packed, dispatched, delivered, cancelled

## Tests
python -m pytest