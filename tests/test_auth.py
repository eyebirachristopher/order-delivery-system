from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def register(username="ada", password="password123"):
    return client.post("/register", json={"username": username, "password": password})


def test_register():
    r = register()
    assert r.status_code == 201
    assert r.json()["username"] == "ada"
    assert "password" not in r.json()


def test_duplicate_username():
    register()
    assert register().status_code == 409


def test_short_password_rejected():
    assert register(password="short").status_code == 422


def test_login_success():
    register()
    r = client.post("/login", data={"username": "ada", "password": "password123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password():
    register()
    r = client.post("/login", data={"username": "ada", "password": "wrongpass1"})
    assert r.status_code == 401


def test_orders_require_token():
    assert client.get("/orders").status_code == 401


def test_orders_reject_bad_token():
    r = client.get("/orders", headers={"Authorization": "Bearer nonsense"})
    assert r.status_code == 401