from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def make_order():
    return client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 2, "address": "London"},
    )


def test_create_order():
    r = make_order()
    assert r.status_code == 201
    assert r.json()["status"] == "pending"


def test_invalid_quantity():
    r = client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 0, "address": "London"},
    )
    assert r.status_code == 422


def test_list_orders():
    make_order()
    make_order()
    assert len(client.get("/orders").json()) == 2


def test_update_status():
    make_order()
    r = client.patch("/orders/1/status", json={"status": "packed"})
    assert r.status_code == 200
    assert r.json()["status"] == "packed"


def test_invalid_status():
    make_order()
    r = client.patch("/orders/1/status", json={"status": "flying"})
    assert r.status_code == 400


def test_missing_order():
    r = client.patch("/orders/99/status", json={"status": "packed"})
    assert r.status_code == 404