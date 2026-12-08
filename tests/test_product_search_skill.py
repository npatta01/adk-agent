import importlib.util
import json
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/product-search/scripts/product_catalog.py"


@pytest.fixture
def catalog(monkeypatch):
    monkeypatch.setenv("ORDER_API_BASE_URL", "https://catalog.example/")
    spec = importlib.util.spec_from_file_location("product_search_catalog", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("  USB-C   chargers & cables  ", "USB-C chargers & cables"),
        ("café equipment under $80", "café equipment under $80"),
    ],
)
def test_search_passes_the_shoppers_query(catalog, monkeypatch, capsys, query, expected):
    def open_search(request, *, timeout):
        url = urlsplit(request.full_url)
        assert url.netloc == "catalog.example"
        assert url.path == "/v1/products/search"
        assert parse_qs(url.query) == {"q": [expected]}
        return BytesIO(b'{"products": []}')

    monkeypatch.setattr(catalog, "urlopen", open_search)

    assert catalog.main(["search", "--query", query]) == 0
    assert json.loads(capsys.readouterr().out) == {"products": []}


def test_details_preserves_the_selected_product_id(catalog, monkeypatch, capsys):
    def open_detail(request, *, timeout):
        assert request.full_url == "https://catalog.example/v1/products/000123"
        return BytesIO(b'{"product_id": "000123", "name": "Example"}')

    monkeypatch.setattr(catalog, "urlopen", open_detail)

    assert catalog.main(["details", "--product-id", "000123"]) == 0
    assert json.loads(capsys.readouterr().out)["product_id"] == "000123"


@pytest.mark.parametrize("status", [404, 503])
def test_details_distinguishes_a_missing_item_from_a_service_error(
    catalog, monkeypatch, capsys, status
):
    def open_detail(request, *, timeout):
        raise HTTPError(request.full_url, status, "error", None, None)

    monkeypatch.setattr(catalog, "urlopen", open_detail)

    exit_code = catalog.main(["details", "--product-id", "123"])
    output = capsys.readouterr()

    if status == 404:
        assert exit_code == 0
        assert json.loads(output.out) == {"product_id": "123", "error": "not_found"}
    else:
        assert exit_code == 1
        assert f"HTTP {status}" in json.loads(output.err)["error"]


@pytest.mark.parametrize(
    "args",
    [["search", "--query", "  "], ["details", "--product-id", "../123"]],
)
def test_invalid_input_stops_before_making_a_request(catalog, monkeypatch, capsys, args):
    def unexpected_request(*args, **kwargs):
        pytest.fail("Invalid input reached the catalog")

    monkeypatch.setattr(catalog, "urlopen", unexpected_request)

    assert catalog.main(args) == 1
    assert json.loads(capsys.readouterr().err)["error"]
