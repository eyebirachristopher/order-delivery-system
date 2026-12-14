import pytest

from app import orders


def test_create_order():
    o = orders.create_order("Ada", "Soap", 2, "London")
    assert o["id"] == 1 and o["status"] == "pending"


def test_update_status():
    orders.create_order("Ada", "Soap", 2, "London")
    assert orders.update_status(1, "packed")["status"] == "packed"


def test_invalid_status():
    orders.create_order("Ada", "Soap", 2, "London")
    with pytest.raises(ValueError):
        orders.update_status(1, "flying")


def test_missing_order():
    with pytest.raises(KeyError):
        orders.update_status(99, "packed")


def test_list_filter():
    orders.create_order("Ada", "Soap", 2, "London")
    orders.create_order("Tunde", "Lotion", 1, "Toronto")
    orders.update_status(1, "packed")
    assert len(orders.list_orders()) == 2
    assert [o["id"] for o in orders.list_orders("packed")] == [1]