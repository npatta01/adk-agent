import pytest


def test_order_tool_uses_the_endpoint_loaded_after_import(monkeypatch):
    import httpx
    import workshop.tools as tools

    requests = []
    original_client = httpx.Client

    def respond(request):
        requests.append(request)
        return httpx.Response(200, json={"order_id": "WM-DEMO-1004"})

    monkeypatch.setattr(
        tools.httpx,
        "Client",
        lambda **kwargs: original_client(
            **kwargs, transport=httpx.MockTransport(respond)
        ),
    )
    monkeypatch.setenv("ORDER_API_BASE_URL", "http://127.0.0.1:46108")

    assert tools.get_order("WM-DEMO-1004") == {"order_id": "WM-DEMO-1004"}
    assert str(requests[0].url) == "http://127.0.0.1:46108/v1/orders/WM-DEMO-1004"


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


def test_get_order_separates_a_missing_order_from_an_api_failure(monkeypatch):
    import httpx
    import workshop.tools as tools

    original_client = httpx.Client

    def respond(request):
        status = 404 if request.url.path.endswith("/WM-DEMO-0404") else 503
        return httpx.Response(status)

    monkeypatch.setattr(
        tools.httpx,
        "Client",
        lambda **kwargs: original_client(
            transport=httpx.MockTransport(respond),
            **kwargs,
        ),
    )

    assert tools.get_order("WM-DEMO-0404") == {
        "order_id": "WM-DEMO-0404",
        "error": "not_found",
    }
    with pytest.raises(tools.OrderAPIError, match="HTTP 503"):
        tools.get_order("WM-DEMO-1003")


def test_get_order_rejects_unknown_id_shape():
    from workshop.tools import get_order

    with pytest.raises(ValueError, match="WM-DEMO-####"):
        get_order("order-123")
