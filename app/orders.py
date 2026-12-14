import json
from pathlib import Path

DB = Path("data/orders.json")
STATUSES = ["pending", "packed", "dispatched", "delivered", "cancelled"]

def _load():
    return json.loads(DB.read_text()) if DB.exists() else []

def _save(orders):
    DB.parent.mkdir(exist_ok=True)
    DB.write_text(json.dumps(orders, indent=2))

def create_order(customer, item, quantity, address):
    orders = _load()
    order = {
        "id": len(orders) + 1,
        "customer": customer,
        "item": item,
        "quantity": quantity,
        "address": address,
        "status": "pending",
    }
    orders.append(order)
    _save(orders)
    return order

def update_status(order_id, status):
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    orders = _load()
    for o in orders:
        if o["id"] == order_id:
            o["status"] = status
            _save(orders)
            return o
    raise KeyError(f"Order {order_id} not found")

def list_orders(status=None):
    orders = _load()
    return [o for o in orders if status is None or o["status"] == status]