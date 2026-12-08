from __future__ import annotations

import importlib.util
import inspect
import json
from pathlib import Path

import httpx
import pytest


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "product-shopping"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCRIPT = SKILL_DIR / "scripts" / "product_catalog.py"


def _load_module():
    assert SCRIPT.exists(), f"missing skill script: {SCRIPT}"
    spec = importlib.util.spec_from_file_location("product_catalog", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_product_shopping_skill_has_one_script() -> None:
    assert SKILL_MD.exists()
    assert SCRIPT.exists()
    assert list((SKILL_DIR / "scripts").glob("*.py")) == [SCRIPT]


def test_skill_instructions_define_both_operations() -> None:
    assert SKILL_MD.exists(), f"missing skill instructions: {SKILL_MD}"
    source = SKILL_MD.read_text(encoding="utf-8")

    assert "name: product-shopping" in source
    assert "scripts/product_catalog.py" in source
    assert "Walmart" not in source
    assert "search" in source
    assert "details" in source
    assert "run_skill_script" in source
    assert "Never invent" in source


def test_product_id_validation_happens_before_http() -> None:
    module = _load_module()

    with pytest.raises(ValueError, match="digits"):
        module.get_product_details("not-an-id")


def test_product_operations_are_synchronous() -> None:
    module = _load_module()

    assert not inspect.iscoroutinefunction(module.search_products)
    assert not inspect.iscoroutinefunction(module.get_product_details)


def test_client_timeout_covers_the_provider_window() -> None:
    module = _load_module()

    assert module.REQUEST_TIMEOUT_SECONDS > 180


def test_cli_supports_search_and_details() -> None:
    module = _load_module()
    parser = module.build_parser()

    search = parser.parse_args(["search", "--query", "55-inch 4K TV"])
    details = parser.parse_args(["details", "--product-id", "123"])

    assert search.operation == "search"
    assert search.query == "55-inch 4K TV"
    assert details.operation == "details"
    assert details.product_id == "123"


def test_search_uses_public_search_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _load_module()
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
    module = _load_module()
    captured = {}

    def fake_get_json(self, path: str, *, params=None):
        captured.update(path=path, params=params)
        return {"product_id": "987654321"}

    monkeypatch.setattr(module.CatalogClient, "_get_json", fake_get_json)

    result = module.get_product_details("987654321")

    assert result == {"product_id": "987654321"}
    assert captured == {"path": "/v1/products/987654321", "params": None}


def test_workshop_catalog_uses_the_configured_service_and_keeps_timeouts_local(monkeypatch) -> None:
    module = _load_module()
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
    module = _load_module()
    client = httpx.Client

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


def test_cli_prints_json(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    module = _load_module()

    def fake_search(query: str):
        return {"query": query, "products": []}

    monkeypatch.setattr(module, "search_products", fake_search)

    assert module.main(["search", "--query", "television"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "query": "television",
        "products": [],
    }
