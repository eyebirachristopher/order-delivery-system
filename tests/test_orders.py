import pytest
from app import orders

@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(orders, "DB", tmp_path / "orders.json")

def test_create_order():
    o = orders.create_order("Ada", "Soap", 2, "Ibadan")
    assert o["id"] == 1 and o["status"] == "pending"

def test_update_status():
    orders.create_order("Ada", "Soap", 2, "Ibadan")
    assert orders.update_status(1, "packed")["status"] == "packed"

def test_invalid_status():
    orders.create_order("Ada", "Soap", 2, "Ibadan")
    with pytest.raises(ValueError):
        orders.update_status(1, "flying")

def test_missing_order():
    with pytest.raises(KeyError):
        orders.update_status(99, "packed")