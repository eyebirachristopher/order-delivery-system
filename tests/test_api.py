from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def auth_headers():
    client.post("/register", json={"username": "ada", "password": "password123"})
    r = client.post("/login", data={"username": "ada", "password": "password123"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def make_order(headers):
    return client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 2, "address": "London"},
        headers=headers,
    )


def test_create_order():
    r = make_order(auth_headers())
    assert r.status_code == 201
    assert r.json()["status"] == "pending"


def test_invalid_quantity():
    r = client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 0, "address": "London"},
        headers=auth_headers(),
    )
    assert r.status_code == 422


def test_list_orders():
    h = auth_headers()
    make_order(h)
    make_order(h)
    assert len(client.get("/orders", headers=h).json()) == 2


def test_update_status():
    h = auth_headers()
    make_order(h)
    r = client.patch("/orders/1/status", json={"status": "packed"}, headers=h)
    assert r.status_code == 200
    assert r.json()["status"] == "packed"


def test_invalid_status():
    h = auth_headers()
    make_order(h)
    r = client.patch("/orders/1/status", json={"status": "flying"}, headers=h)
    assert r.status_code == 400


def test_missing_order():
    r = client.patch(
        "/orders/99/status", json={"status": "packed"}, headers=auth_headers()
    )
    assert r.status_code == 404