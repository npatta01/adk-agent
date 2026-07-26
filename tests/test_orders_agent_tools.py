from __future__ import annotations

import importlib.util
from pathlib import Path

import httpx
import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "notebooks" / "orders_agent_tools.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("orders_agent_tools", MODULE_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


module = _load_module()


def test_list_orders_sends_inclusive_dates(monkeypatch):
    seen = {}

    def fake_get(path, *, params=None):
        seen.update(path=path, params=params)
        return [{"order_id": "WM-DEMO-1004", "status": "processing"}]

    monkeypatch.setattr(module, "_get_json", fake_get)
    result = module.list_orders("2026-07-01", "2026-07-31")

    assert seen == {
        "path": "/v1/orders",
        "params": {"start_date": "2026-07-01", "end_date": "2026-07-31"},
    }
    assert result[0]["order_id"] == "WM-DEMO-1004"


def test_get_order_uses_valid_demo_id(monkeypatch):
    monkeypatch.setattr(
        module,
        "_get_json",
        lambda path, *, params=None: {"order_id": path.rsplit("/", 1)[-1]},
    )
    assert module.get_order("WM-DEMO-1004") == {"order_id": "WM-DEMO-1004"}


@pytest.mark.parametrize("value", ["", "2026/07/01", "July 1, 2026"])
def test_list_orders_rejects_malformed_dates_before_calling_service(monkeypatch, value):
    def unexpected_get(*args, **kwargs):
        raise AssertionError("_get_json must not be called for invalid dates")

    monkeypatch.setattr(module, "_get_json", unexpected_get)

    with pytest.raises(ValueError, match="^dates must use YYYY-MM-DD format$"):
        module.list_orders(value, "2026-07-31")


def test_list_orders_rejects_descending_date_range(monkeypatch):
    def unexpected_get(*args, **kwargs):
        raise AssertionError("_get_json must not be called for an invalid range")

    monkeypatch.setattr(module, "_get_json", unexpected_get)

    with pytest.raises(ValueError, match="^start_date must not be after end_date$"):
        module.list_orders("2026-07-31", "2026-07-01")


@pytest.mark.parametrize("order_id", ["", "1004", "WM-DEMO-4", "WM-DEMO-ABCD"])
def test_get_order_rejects_invalid_demo_ids(monkeypatch, order_id):
    def unexpected_get(*args, **kwargs):
        raise AssertionError("_get_json must not be called for invalid IDs")

    monkeypatch.setattr(module, "_get_json", unexpected_get)

    with pytest.raises(ValueError, match="^order_id must match WM-DEMO-####$"):
        module.get_order(order_id)


def test_list_orders_rejects_non_list_payload(monkeypatch):
    monkeypatch.setattr(module, "_get_json", lambda path, *, params=None: {"orders": []})

    with pytest.raises(
        module.OrderAPIError,
        match="^The orders service returned invalid order summaries\\.$",
    ):
        module.list_orders("2026-07-01", "2026-07-31")


def test_get_order_rejects_non_object_payload(monkeypatch):
    monkeypatch.setattr(module, "_get_json", lambda path, *, params=None: [])

    with pytest.raises(
        module.OrderAPIError,
        match="^The orders service returned invalid order details\\.$",
    ):
        module.get_order("WM-DEMO-1004")


def test_get_json_translates_timeout_without_extra_detail(monkeypatch):
    class TimeoutClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, path, *, params=None):
            raise httpx.TimeoutException("connection timed out")

    monkeypatch.setattr(module.httpx, "Client", TimeoutClient)

    with pytest.raises(module.OrderAPIError) as exc_info:
        module._get_json("/health")

    assert str(exc_info.value) == "The orders service timed out; retry the cell once."


def test_get_json_hides_http_error_body(monkeypatch):
    request = httpx.Request("GET", "https://example.test/v1/orders")
    response = httpx.Response(500, request=request, text="do-not-expose")

    class ErrorClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, path, *, params=None):
            return response

    monkeypatch.setattr(module.httpx, "Client", ErrorClient)

    with pytest.raises(module.OrderAPIError) as exc_info:
        module._get_json("/v1/orders")

    assert str(exc_info.value) == "The orders service returned HTTP 500."
    assert "do-not-expose" not in str(exc_info.value)


def test_healthcheck_rejects_unhealthy_payload(monkeypatch):
    monkeypatch.setattr(module, "_get_json", lambda path, *, params=None: {"status": "down"})

    with pytest.raises(
        module.OrderAPIError,
        match="^The orders service health check did not return status=ok\\.$",
    ):
        module.healthcheck()
