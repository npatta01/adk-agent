from __future__ import annotations

import inspect
import json

import httpx
import pytest


from workshop import catalog as module


def test_product_id_validation_happens_before_http() -> None:

    with pytest.raises(ValueError, match="digits"):
        module.get_product_details("not-an-id")


def test_product_operations_are_synchronous() -> None:

    assert not inspect.iscoroutinefunction(module.search_products)
    assert not inspect.iscoroutinefunction(module.get_product_details)


def test_client_timeout_covers_the_provider_window() -> None:

    assert module.REQUEST_TIMEOUT_SECONDS > 180


def test_cli_supports_search_and_details() -> None:
    parser = module.build_parser()

    search = parser.parse_args(["search", "--query", "55-inch 4K TV"])
    details = parser.parse_args(["details", "--product-id", "123"])

    assert search.operation == "search"
    assert search.query == "55-inch 4K TV"
    assert details.operation == "details"
    assert details.product_id == "123"


def test_search_uses_public_search_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = {}

    def fake_get_json(self, path: str, *, params=None):
        captured.update(path=path, params=params)
        return {"products": []}

    monkeypatch.setattr(module.CatalogClient, "_get_json", fake_get_json)

    result = module.search_products("  55-inch   4K TV  ")

    assert result == {"products": []}
    assert captured == {
        "path": "/v1/products/search",
        "params": {"q": "55-inch 4K TV"},
    }


def test_details_uses_numeric_product_path(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = {}

    def fake_get_json(self, path: str, *, params=None):
        captured.update(path=path, params=params)
        return {"product_id": "987654321"}

    monkeypatch.setattr(module.CatalogClient, "_get_json", fake_get_json)

    result = module.get_product_details("987654321")

    assert result == {"product_id": "987654321"}
    assert captured == {"path": "/v1/products/987654321", "params": None}


def test_workshop_catalog_uses_the_configured_service_and_keeps_timeouts_local(monkeypatch) -> None:
    monkeypatch.setenv("ORDER_API_BASE_URL", "https://workshop.example")
    client = httpx.Client
    requests = []

    def handle(request):
        requests.append((str(request.url), request.extensions["timeout"]["read"]))
        return httpx.Response(200, json={"products": []})

    monkeypatch.setattr(
        module.httpx, "Client",
        lambda **options: client(transport=httpx.MockTransport(handle), **options),
    )

    assert module.CatalogClient(timeout=660).search_products(" oat  milk ") == {"products": []}
    assert module.search_products(" TV ") == {"products": []}
    assert requests == [
        ("https://workshop.example/v1/products/search?q=oat+milk", 660),
        ("https://workshop.example/v1/products/search?q=TV", 200),
    ]


def test_workshop_catalog_only_returns_not_found_for_a_real_product_404(monkeypatch) -> None:
    client = httpx.Client
    monkeypatch.setenv("ORDER_API_BASE_URL", "http://127.0.0.1:46108")

    def handle(request):
        status = 404 if request.url.path.endswith("/123") else 503
        return httpx.Response(status)

    monkeypatch.setattr(
        module.httpx, "Client",
        lambda **options: client(transport=httpx.MockTransport(handle), **options),
    )

    catalog = module.CatalogClient(missing_product_as_result=True)
    assert catalog.get_product_details("123") == {"product_id": "123", "error": "not_found"}
    with pytest.raises(RuntimeError, match="HTTP 503"):
        catalog.get_product_details("456")
    with pytest.raises(RuntimeError, match="HTTP 404"):
        module.get_product_details("123")


def test_local_mode_rejects_a_stale_remote_catalog_url(monkeypatch) -> None:
    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.setenv("ORDER_API_BASE_URL", "https://workshop.example")

    with pytest.raises(RuntimeError, match="remote ORDER_API_BASE_URL"):
        module.search_products("TV")


def test_cli_prints_json(monkeypatch: pytest.MonkeyPatch, capsys) -> None:

    def fake_search(query: str):
        return {"query": query, "products": []}

    monkeypatch.setattr(module, "search_products", fake_search)

    assert module.main(["search", "--query", "television"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "query": "television",
        "products": [],
    }
