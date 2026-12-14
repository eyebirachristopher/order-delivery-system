# Order and Delivery System

Stage 1: CLI + JSON storage.

## Setup
python -m venv .venv
.venv\Scripts\activate
python -m pip install pytest

## Usage
python -m app.cli create <customer> <item> <quantity> <address>
python -m app.cli update <order_id> <status>
python -m app.cli list [--status <status>]

Statuses: pending, packed, dispatched, delivered, cancelled

## Tests
python -m pytest