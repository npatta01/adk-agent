from __future__ import annotations

import json
import io
import logging
from collections.abc import Callable
from contextlib import contextmanager
from datetime import date

import pytest
from fastapi import Request
from fastapi.testclient import TestClient

from walmart_demo.app import _canonical_route, create_app
from walmart_demo.config import Settings
from walmart_demo.errors import (
    InvalidRequest,
    NotFound,
    ProviderFailure,
    ProviderTimeout,
    QuotaExhausted,
)
from walmart_demo.order_service import OrderService
from walmart_demo.ports import QuotaState
from walmart_demo.adapters.memory import MemoryStateStore
from walmart_demo.product_service import ProductService
from walmart_demo.observability import (
    StructuredJSONFormatter,
    configure_structured_logging,
)


V1_REQUESTS = (
    ("/v1/products/search", {"q": "table"}),
    ("/v1/products/22048376", {}),
    ("/v1/orders", {"start_date": "2026-01-01", "end_date": "2026-01-31"}),
    ("/v1/orders/WM-DEMO-1001", {}),
)


@contextmanager
def _capture_request_logs(caplog: pytest.LogCaptureFixture):
    """Capture a dedicated non-propagating logger without changing production flow."""

    request_logger = logging.getLogger("walmart_demo.request")
    request_logger.addHandler(caplog.handler)
    try:
        with caplog.at_level(logging.INFO, logger="walmart_demo.request"):
            yield
    finally:
        request_logger.removeHandler(caplog.handler)


@contextmanager
def _capture_app_logs(caplog: pytest.LogCaptureFixture):
    """Capture the dedicated app-error stream without enabling propagation."""

    app_logger = logging.getLogger("walmart_demo.app")
    app_logger.addHandler(caplog.handler)
    try:
        with caplog.at_level(logging.ERROR, logger="walmart_demo.app"):
            yield
    finally:
        app_logger.removeHandler(caplog.handler)


def test_health_docs_and_openapi_are_public(client: TestClient):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200


@pytest.mark.parametrize(("path", "params"), V1_REQUESTS)
def test_every_v1_endpoint_is_public(
    client: TestClient, path: str, params: dict[str, str]
):
    response = client.get(path, params=params)

    assert response.status_code == 200


def test_legacy_key_inputs_are_ignored(client: TestClient):
    from_query = client.get(
        "/v1/products/search", params={"q": "table", "api_key": "demo-secret"}
    )
    client.cookies.set("api_key", "demo-secret")
    from_cookie = client.get("/v1/products/search", params={"q": "table"})

    assert from_query.status_code == 200
    assert from_cookie.status_code == 200


@pytest.mark.asyncio
async def test_non_ascii_malformed_bearer_does_not_block_public_route(
    settings: Settings, product_service, order_service: OrderService
):
    app = create_app(settings, product_service, order_service)
    messages: list[dict] = []
    request_sent = False

    async def receive() -> dict:
        nonlocal request_sent
        if not request_sent:
            request_sent = True
            return {"type": "http.request", "body": b"", "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict) -> None:
        messages.append(message)

    await app(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/v1/orders/WM-DEMO-1001",
            "raw_path": b"/v1/orders/WM-DEMO-1001",
            "query_string": b"",
            "headers": [(b"authorization", b"Bearer \xff")],
            "client": ("127.0.0.1", 1234),
            "server": ("testserver", 80),
            "root_path": "",
        },
        receive,
        send,
    )

    start = next(message for message in messages if message["type"] == "http.response.start")
    body = b"".join(
        message.get("body", b"")
        for message in messages
        if message["type"] == "http.response.body"
    )
    assert start["status"] == 200
    assert json.loads(body)["order_id"] == "WM-DEMO-1001"


def test_openapi_has_exactly_four_public_v1_operations(client: TestClient):
    schema = client.get("/openapi.json").json()
    v1_operations = {
        (path, method)
        for path, path_item in schema["paths"].items()
        if path.startswith("/v1")
        for method in path_item
        if method in {"get", "post", "put", "patch", "delete"}
    }

    assert v1_operations == {
        ("/v1/products/search", "get"),
        ("/v1/products/{product_id}", "get"),
        ("/v1/orders", "get"),
        ("/v1/orders/{order_id}", "get"),
    }
    assert "securitySchemes" not in schema.get("components", {})
    for path, method in v1_operations:
        assert "security" not in schema["paths"][path][method]


def test_openapi_documents_runtime_errors_and_product_headers(client: TestClient):
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]
    expected_errors = {
        "/v1/products/search": {"400", "429", "500", "502", "504"},
        "/v1/products/{product_id}": {
            "400",
            "404",
            "429",
            "500",
            "502",
            "504",
        },
        "/v1/orders": {"400", "500"},
        "/v1/orders/{order_id}": {"404", "500"},
    }

    for path, error_statuses in expected_errors.items():
        responses = paths[path]["get"]["responses"]
        assert "422" not in responses
        assert error_statuses <= set(responses)
        for status in error_statuses:
            schema_ref = responses[status]["content"]["application/json"]["schema"]
            assert schema_ref == {"$ref": "#/components/schemas/ErrorEnvelope"}

    expected_headers = {
        "X-Cache",
        "X-Quota-Limit",
        "X-Quota-Used",
        "X-Quota-Remaining",
    }
    for path in ("/v1/products/search", "/v1/products/{product_id}"):
        for response in paths[path]["get"]["responses"].values():
            assert set(response.get("headers", {})) == expected_headers


def test_search_passes_query_and_returns_cache_and_quota_headers(
    client: TestClient,
    auth_headers: dict[str, str],
    provider,
):
    response = client.get(
        "/v1/products/search",
        params={"q": "  Dining   TABLE  "},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert provider.search_queries == ["dining table"]
    assert len(response.json()["products"]) <= 10
    assert response.headers["x-cache"] == "MISS"
    assert response.headers["x-quota-limit"] == "3"
    assert response.headers["x-quota-used"] == "1"
    assert response.headers["x-quota-remaining"] == "2"

    cached = client.get(
        "/v1/products/search",
        params={"q": "dining table"},
        headers=auth_headers,
    )
    assert cached.headers["x-cache"] == "HIT"
    assert cached.headers["x-quota-used"] == "1"


def test_whitespace_only_search_is_a_public_invalid_request(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get(
        "/v1/products/search", params={"q": "   "}, headers=auth_headers
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


@pytest.mark.parametrize("product_id", ["abc", "12.3", "-1", "1" * 33])
def test_product_detail_rejects_non_decimal_id(
    client: TestClient, auth_headers: dict[str, str], product_id: str
):
    response = client.get(f"/v1/products/{product_id}", headers=auth_headers)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_product_detail_returns_product_and_quota_headers(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get("/v1/products/22048376", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["product_id"] == "22048376"
    assert response.headers["x-cache"] == "MISS"
    assert response.headers["x-quota-used"] == "1"
    assert isinstance(response.json()["price"], (int, float))


def test_unknown_live_walmart_product_maps_to_404(
    settings: Settings, auth_headers: dict[str, str], order_service: OrderService
):
    app = create_app(
        settings,
        product_service=RaisingProductService(NotFound),
        order_service=order_service,
    )
    response = TestClient(app, raise_server_exceptions=False).get(
        "/v1/products/999999999", headers=auth_headers
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.parametrize(
    ("error", "expected_status"),
    [
        (NotFound(), 404),
        (ProviderFailure(), 502),
        (ProviderTimeout(), 504),
    ],
)
def test_live_product_errors_include_truthful_cache_and_quota_headers(
    settings: Settings,
    auth_headers: dict[str, str],
    order_service: OrderService,
    provider,
    error: Exception,
    expected_status: int,
):
    state = MemoryStateStore(limit=3)
    async def fail(_product_id: str):
        raise error
    provider.get_product = fail
    app = create_app(
        settings,
        ProductService(cache=state, quota=state, provider=provider),
        order_service,
    )

    response = TestClient(app, raise_server_exceptions=False).get(
        "/v1/products/999999999", headers=auth_headers
    )

    assert response.status_code == expected_status
    assert response.headers["x-cache"] == "MISS"
    assert response.headers["x-quota-limit"] == "3"
    assert response.headers["x-quota-used"] == "1"
    assert response.headers["x-quota-remaining"] == "2"


def test_quota_error_has_headers_and_teaches_remaining_operations(
    settings: Settings,
    auth_headers: dict[str, str],
    order_service: OrderService,
    provider,
):
    state = MemoryStateStore(limit=1)
    import asyncio
    asyncio.run(state.reserve())
    app = create_app(
        settings,
        ProductService(cache=state, quota=state, provider=provider),
        order_service,
    )

    response = TestClient(app, raise_server_exceptions=False).get(
        "/v1/products/22048376", headers=auth_headers
    )

    assert response.status_code == 429
    assert response.headers["x-cache"] == "MISS"
    assert response.headers["x-quota-limit"] == "1"
    assert response.headers["x-quota-used"] == "1"
    assert response.headers["x-quota-remaining"] == "0"
    message = response.json()["error"]["message"].lower()
    assert "cached products" in message
    assert "orders" in message
    assert provider.product_ids == []


def test_structured_request_log_has_safe_required_fields(
    client: TestClient,
    settings: Settings,
    auth_headers: dict[str, str],
    caplog: pytest.LogCaptureFixture,
):
    with _capture_request_logs(caplog):
        response = client.get(
            "/v1/products/search",
            params={"q": "private query"},
            headers={**auth_headers, "X-Request-ID": "attacker-controlled"},
        )

    record = next(record for record in caplog.records if record.name == "walmart_demo.request")
    assert response.headers["x-request-id"] == record.request_id
    assert record.route == "/v1/products/search"
    assert record.status == 200
    assert record.duration_ms >= 0
    assert record.cache_status == "MISS"
    assert record.bright_data_called is True
    assert "private query" not in caplog.text
    assert settings.brightdata_api_key not in caplog.text
    assert record.request_id != "attacker-controlled"


def test_structured_json_formatter_emits_actual_telemetry_fields():
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(StructuredJSONFormatter())
    record = logging.LogRecord(
        "walmart_demo.request", logging.INFO, __file__, 1,
        "request_complete", (), None
    )
    record.request_id = "safe-id"
    record.route = "/v1/products/{product_id}"
    record.status = 502
    record.duration_ms = 12.5
    record.cache_status = "MISS"
    record.bright_data_called = True

    handler.emit(record)

    assert json.loads(output.getvalue()) == {
        "event": "request_complete",
        "level": "INFO",
        "request_id": "safe-id",
        "route": "/v1/products/{product_id}",
        "status": 502,
        "duration_ms": 12.5,
        "cache_status": "MISS",
        "bright_data_called": True,
    }


def test_configured_request_logger_writes_json_to_its_stdout_handler():
    configure_structured_logging()
    request_logger = logging.getLogger("walmart_demo.request")
    handler = next(
        handler
        for handler in request_logger.handlers
        if getattr(handler, "_walmart_json", False)
    )
    output = io.StringIO()
    previous_stream = handler.stream
    handler.setStream(output)
    try:
        request_logger.info(
            "request_complete",
            extra={
                "request_id": "configured-id",
                "route": "/health",
                "status": 200,
                "duration_ms": 0.5,
                "cache_status": "NOT_APPLICABLE",
                "bright_data_called": False,
            },
        )
    finally:
        handler.setStream(previous_stream)

    emitted = json.loads(output.getvalue())
    assert emitted["event"] == "request_complete"
    assert emitted["request_id"] == "configured-id"
    assert emitted["route"] == "/health"
    assert request_logger.propagate is False


def test_canonical_route_fails_closed_without_a_matched_route():
    request = Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/attacker-controlled/private",
            "headers": [],
            "query_string": b"secret=value",
        }
    )

    assert _canonical_route(request) == "UNMATCHED"


def test_cached_and_order_request_logs_mark_no_provider_call(
    client: TestClient,
    auth_headers: dict[str, str],
    caplog: pytest.LogCaptureFixture,
):
    client.get("/v1/products/22048376", headers=auth_headers)
    caplog.clear()
    with _capture_request_logs(caplog):
        client.get("/v1/products/22048376", headers=auth_headers)
        client.get("/v1/orders/WM-DEMO-1001", headers=auth_headers)

    records = [record for record in caplog.records if record.name == "walmart_demo.request"]
    assert [(r.route, r.cache_status, r.bright_data_called) for r in records] == [
        ("/v1/products/{product_id}", "HIT", False),
        ("/v1/orders/{order_id}", "NOT_APPLICABLE", False),
    ]


def test_orders_use_iso_dates_and_inclusive_filtering(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get(
        "/v1/orders",
        params={"start_date": "2026-07-03", "end_date": "2026-07-03"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert [order["order_id"] for order in response.json()] == ["WM-DEMO-1001"]

    invalid = client.get(
        "/v1/orders",
        params={"start_date": "07/03/2026", "end_date": "2026-07-03"},
        headers=auth_headers,
    )
    assert invalid.status_code == 400
    assert invalid.json()["error"]["code"] == "invalid_request"


def test_orders_allow_both_dates_to_be_omitted(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get("/v1/orders", headers=auth_headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    parameters = client.get("/openapi.json").json()["paths"]["/v1/orders"]["get"][
        "parameters"
    ]
    date_parameters = {
        parameter["name"]: parameter for parameter in parameters
        if parameter["name"] in {"start_date", "end_date"}
    }
    assert date_parameters["start_date"]["required"] is False
    assert date_parameters["end_date"]["required"] is False


def test_orders_reject_only_one_date(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get(
        "/v1/orders",
        params={"start_date": "2026-06-01"},
        headers=auth_headers,
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_order_money_serializes_as_json_numbers(
    client: TestClient, auth_headers: dict[str, str]
):
    summary = client.get(
        "/v1/orders",
        params={"start_date": "2026-07-01", "end_date": "2026-07-31"},
        headers=auth_headers,
    ).json()[0]
    detail = client.get(
        f"/v1/orders/{summary['order_id']}", headers=auth_headers
    ).json()

    assert isinstance(summary["total"], (int, float))
    assert isinstance(detail["total"], (int, float))
    assert isinstance(detail["items"][0]["unit_price"], (int, float))
    assert isinstance(detail["items"][0]["subtotal"], (int, float))


@pytest.mark.parametrize(
    ("start_date", "end_date", "expected_status"),
    [
        ("2026-01-02", "2026-01-01", 400),
        ("2025-01-01", "2026-01-02", 200),
        ("2025-01-01", "2026-01-03", 400),
    ],
)
def test_order_date_range_bounds(
    client: TestClient,
    auth_headers: dict[str, str],
    start_date: str,
    end_date: str,
    expected_status: int,
):
    response = client.get(
        "/v1/orders",
        params={"start_date": start_date, "end_date": end_date},
        headers=auth_headers,
    )

    assert response.status_code == expected_status
    if expected_status == 400:
        assert response.json()["error"]["code"] == "invalid_request"


class RaisingProductService:
    def __init__(self, error_factory: Callable[[], Exception]) -> None:
        self._error_factory = error_factory

    async def search(self, query: str):
        del query
        raise self._error_factory()

    async def get_product(self, product_id: str):
        del product_id
        raise self._error_factory()

    async def quota_state(self) -> QuotaState:
        return QuotaState(limit=3, used=0)


class QuotaReadFailureProductService(RaisingProductService):
    async def quota_state(self) -> QuotaState:
        raise RuntimeError("quota-read-secret")


class ProviderFailureSubclass(ProviderFailure):
    pass


@pytest.mark.parametrize(
    ("error_factory", "status", "code"),
    [
        (QuotaExhausted, 429, "quota_exhausted"),
        (NotFound, 404, "not_found"),
        (ProviderFailure, 502, "provider_failure"),
        (ProviderFailureSubclass, 502, "provider_failure"),
        (ProviderTimeout, 504, "provider_timeout"),
        (lambda: InvalidRequest("bad public input"), 400, "invalid_request"),
        (lambda: ValueError("internal-value-secret"), 500, "internal_error"),
        (RuntimeError, 500, "internal_error"),
    ],
)
def test_domain_and_unexpected_errors_use_stable_envelope(
    settings: Settings,
    auth_headers: dict[str, str],
    error_factory: Callable[[], Exception],
    status: int,
    code: str,
):
    app = create_app(
        settings,
        product_service=RaisingProductService(error_factory),
        order_service=OrderService(),
    )
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(
        "/v1/products/search", params={"q": "table"}, headers=auth_headers
    )

    assert response.status_code == status
    assert set(response.json()) == {"error"}
    assert response.json()["error"]["code"] == code
    assert isinstance(response.json()["error"]["message"], str)
    assert response.json()["error"]["message"]
    assert "internal-value-secret" not in response.text
    assert response.headers["x-cache"] == "NOT_APPLICABLE"
    assert response.headers["x-quota-limit"] == "3"
    assert response.headers["x-quota-used"] == "0"
    assert response.headers["x-quota-remaining"] == "3"


@pytest.mark.parametrize("error_type", [ProviderFailure, ProviderTimeout])
def test_provider_error_details_are_sanitized(
    settings: Settings,
    auth_headers: dict[str, str],
    error_type: type[ProviderFailure | ProviderTimeout],
):
    app = create_app(
        settings,
        product_service=RaisingProductService(
            lambda: error_type("raw upstream body includes provider-secret")
        ),
        order_service=OrderService(),
    )
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(
        "/v1/products/search", params={"q": "table"}, headers=auth_headers
    )

    assert response.status_code in {502, 504}
    assert "provider-secret" not in response.text
    assert response.json()["error"]["message"] == error_type.default_message


def test_unexpected_error_logging_omits_message_and_traceback(
    settings: Settings,
    auth_headers: dict[str, str],
    caplog: pytest.LogCaptureFixture,
):
    app = create_app(
        settings,
        product_service=RaisingProductService(
            lambda: RuntimeError("do-not-log-this-secret")
        ),
        order_service=OrderService(),
    )
    client = TestClient(app, raise_server_exceptions=False)

    with _capture_app_logs(caplog):
        response = client.get(
            "/v1/products/987654321", params={"attacker": "private"},
            headers=auth_headers
        )

    assert response.status_code == 500
    assert "do-not-log-this-secret" not in caplog.text
    record = caplog.records[-1]
    assert record.exc_info is None
    assert record.getMessage() == "app_error"
    assert record.error_type == "RuntimeError"
    assert record.route == "/v1/products/{product_id}"
    assert "987654321" not in caplog.text
    assert "private" not in caplog.text


@pytest.mark.parametrize(
    ("primary_error", "expected_status", "expected_code"),
    [
        (ProviderFailure, 502, "provider_failure"),
        (lambda: RuntimeError("primary-secret"), 500, "internal_error"),
    ],
)
def test_primary_error_survives_quota_state_read_failure(
    settings: Settings,
    auth_headers: dict[str, str],
    order_service: OrderService,
    caplog: pytest.LogCaptureFixture,
    primary_error: Callable[[], Exception],
    expected_status: int,
    expected_code: str,
):
    app = create_app(
        settings,
        product_service=QuotaReadFailureProductService(primary_error),
        order_service=order_service,
    )

    with caplog.at_level(logging.ERROR, logger="walmart_demo.app"):
        response = TestClient(app, raise_server_exceptions=False).get(
            "/v1/products/search",
            params={"q": "table"},
            headers=auth_headers,
        )

    assert response.status_code == expected_status
    assert response.json()["error"]["code"] == expected_code
    assert response.headers["x-cache"] == "NOT_APPLICABLE"
    assert response.headers["x-quota-limit"] == "3"
    assert "x-quota-used" not in response.headers
    assert "x-quota-remaining" not in response.headers
    assert "quota-read-secret" not in response.text
    assert "quota-read-secret" not in caplog.text
    assert "primary-secret" not in response.text
    assert "primary-secret" not in caplog.text


def test_unknown_order_maps_to_not_found(
    client: TestClient, auth_headers: dict[str, str]
):
    response = client.get("/v1/orders/WM-DEMO-9999", headers=auth_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
    assert "WM-DEMO-9999" in response.json()["error"]["message"]
