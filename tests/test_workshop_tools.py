import pytest


def test_get_store_hours_returns_saturday_closing_time():
    from workshop.tools import get_store_hours

    assert get_store_hours("Seattle Downtown", "Saturday") == {
        "status": "ok",
        "store_name": "Seattle Downtown",
        "day": "Saturday",
        "opens": "9:00 AM",
        "closes": "8:00 PM",
        "timezone": "America/Los_Angeles",
    }


def test_list_orders_rejects_reversed_date_range():
    from workshop.tools import list_orders

    with pytest.raises(ValueError, match="start_date must not be after end_date"):
        list_orders("2026-07-31", "2026-07-01")


def test_get_order_rejects_unknown_id_shape():
    from workshop.tools import get_order

    with pytest.raises(ValueError, match="WM-DEMO-####"):
        get_order("order-123")
