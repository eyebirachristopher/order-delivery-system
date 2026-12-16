import httpx
import pytest
from fastapi.testclient import TestClient

from app import webhooks
from app.main import app

client = TestClient(app)
URL = "http://example.test/hook"


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(webhooks.time, "sleep", lambda seconds: None)


def fake_post_with(monkeypatch, results):
    calls = []

    def fake_post(url, json=None, timeout=None):
        calls.append((url, json))
        result = results[len(calls) - 1]
        if isinstance(result, Exception):
            raise result
        return FakeResponse(result)

    monkeypatch.setattr(webhooks.httpx, "post", fake_post)
    return calls


def auth_headers():
    client.post("/register", json={"username": "ada", "password": "password123"})
    r = client.post("/login", data={"username": "ada", "password": "password123"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_no_url_skips(monkeypatch):
    calls = fake_post_with(monkeypatch, [200])
    assert webhooks.send_webhook("order.created", {}) is False
    assert calls == []


def test_success_first_try(monkeypatch):
    monkeypatch.setenv("WEBHOOK_URL", URL)
    calls = fake_post_with(monkeypatch, [200])
    assert webhooks.send_webhook("order.created", {"id": 1}) is True
    assert len(calls) == 1
    assert calls[0][1] == {"event": "order.created", "data": {"id": 1}}


def test_retries_then_succeeds(monkeypatch):
    monkeypatch.setenv("WEBHOOK_URL", URL)
    calls = fake_post_with(monkeypatch, [500, 500, 200])
    assert webhooks.send_webhook("order.created", {}) is True
    assert len(calls) == 3


def test_gives_up_after_three_attempts(monkeypatch):
    monkeypatch.setenv("WEBHOOK_URL", URL)
    calls = fake_post_with(monkeypatch, [httpx.ConnectError("down")] * 3)
    assert webhooks.send_webhook("order.created", {}) is False
    assert len(calls) == 3


def test_create_order_sends_webhook(monkeypatch):
    sent = []
    monkeypatch.setattr(
        webhooks, "send_webhook", lambda event, data: sent.append((event, data))
    )
    r = client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 2, "address": "London"},
        headers=auth_headers(),
    )
    assert r.status_code == 201
    assert sent[0][0] == "order.created"
    assert sent[0][1]["id"] == 1


def test_status_update_sends_webhook(monkeypatch):
    sent = []
    monkeypatch.setattr(
        webhooks, "send_webhook", lambda event, data: sent.append((event, data))
    )
    h = auth_headers()
    client.post(
        "/orders",
        json={"customer": "Ada", "item": "Soap", "quantity": 2, "address": "London"},
        headers=h,
    )
    client.patch("/orders/1/status", json={"status": "packed"}, headers=h)
    assert sent[-1][0] == "order.status_updated"
    assert sent[-1][1]["status"] == "packed"