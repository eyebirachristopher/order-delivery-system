from app.db import get_conn

STATUSES = ["pending", "packed", "dispatched", "delivered", "cancelled"]


def create_order(customer, item, quantity, address):
    with get_conn() as conn:
        return conn.execute(
            """
            INSERT INTO orders (customer, item, quantity, address)
            VALUES (%s, %s, %s, %s)
            RETURNING *
            """,
            (customer, item, quantity, address),
        ).fetchone()


def update_status(order_id, status):
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    with get_conn() as conn:
        row = conn.execute(
            "UPDATE orders SET status = %s WHERE id = %s RETURNING *",
            (status, order_id),
        ).fetchone()
    if row is None:
        raise KeyError(f"Order {order_id} not found")
    return row


def list_orders(status=None):
    with get_conn() as conn:
        if status is None:
            return conn.execute("SELECT * FROM orders ORDER BY id").fetchall()
        return conn.execute(
            "SELECT * FROM orders WHERE status = %s ORDER BY id", (status,)
        ).fetchall()