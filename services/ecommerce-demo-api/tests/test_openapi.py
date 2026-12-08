"""Contracts exposed to REST clients through the generated OpenAPI document."""

import httpx2 as httpx
from jsonschema import Draft202012Validator
import pytest

from ecommerce_demo_api import app as service
from ecommerce_demo_api.config import Settings
from ecommerce_demo_api.firestore_store import FirestoreStore


def _resolve(document, schema):
    if "$ref" in schema:
        return document["components"]["schemas"][schema["$ref"].rsplit("/", 1)[-1]]
    return schema


def _validate_response(document, path, response):
    schema = document["paths"][path]["get"]["responses"][str(response.status_code)][
        "content"
    ]["application/json"]["schema"]
    Draft202012Validator(
        {**schema, "components": document["components"]}
    ).validate(response.json())


@pytest.mark.parametrize(
    "path,is_list,required_fields",
    [
        ("/v1/products/search", False, {"query", "count", "cached", "products"}),
        ("/v1/products/{product_id}", False, {"product_id", "name", "price", "specifications", "cached"}),
        ("/v1/orders", True, {"order_id", "order_date", "status", "total", "item_count"}),
        ("/v1/orders/{order_id}", False, {"order_id", "items", "shipping_address"}),
        ("/v1/animal-facts/random", False, {"animal", "fact"}),
        ("/health", False, {"status"}),
    ],
)
def test_each_rest_endpoint_documents_its_response_fields(path, is_list, required_fields):
    document = service.app.openapi()
    assert path in document["paths"], f"{path} is missing from OpenAPI"
    schema = document["paths"][path]["get"]["responses"]["200"]["content"][
        "application/json"
    ]["schema"]
    schema = _resolve(document, schema)
    if is_list:
        assert schema["type"] == "array"
        schema = _resolve(document, schema["items"])
    assert schema.get("type") == "object", f"{path} has no concrete response schema"
    assert required_fields <= set(schema["properties"])
    assert required_fields <= set(schema["required"])


@pytest.mark.parametrize(
    "path,status_codes",
    [
        ("/v1/products/search", {429, 502, 503, 504}),
        ("/v1/products/{product_id}", {404, 429, 502, 503, 504}),
        ("/v1/orders", {400}),
        ("/v1/orders/{order_id}", {404}),
    ],
)
def test_expected_business_errors_have_typed_response_bodies(path, status_codes):
    document = service.app.openapi()
    responses = document["paths"][path]["get"]["responses"]
    for status_code in status_codes:
        assert str(status_code) in responses, f"{path} does not document {status_code}"
        schema = responses[str(status_code)]["content"]["application/json"]["schema"]
        schema = _resolve(document, schema)
        assert schema["properties"]["detail"]["type"] == "string"
        assert "detail" in schema["required"]


@pytest.mark.asyncio
async def test_real_success_payloads_match_their_published_schemas(monkeypatch):
    memory = FirestoreStore(service.settings, use_memory=True)
    monkeypatch.setattr(service.products, "store", memory)
    monkeypatch.setattr(service, "store", memory)

    async def provider_search(query):
        return [{"us_item_id": "123", "name": "Demo tablet", "price": "29.50"}]

    async def provider_product(product_id):
        return [{"us_item_id": product_id, "name": "Demo tablet", "price": "29.50"}]

    monkeypatch.setattr(service.products, "provider_search", provider_search)
    monkeypatch.setattr(service.products, "provider_product", provider_product)
    document = service.app.openapi()
    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(transport=transport, base_url="https://demo.run.app") as client:
        for schema_path, url, params in [
            ("/v1/products/search", "/v1/products/search", {"q": "tablet"}),
            ("/v1/products/{product_id}", "/v1/products/123", None),
            ("/v1/orders", "/v1/orders", {"start_date": "2026-01-01", "end_date": "2026-12-31"}),
            ("/v1/orders/{order_id}", "/v1/orders/WM-DEMO-1001", None),
            ("/v1/animal-facts/random", "/v1/animal-facts/random", None),
            ("/health", "/health", None),
        ]:
            response = await client.get(url, params=params)
            assert response.status_code == 200, (url, response.text)
            _validate_response(document, schema_path, response)


@pytest.mark.asyncio
async def test_actual_errors_match_their_published_schemas(monkeypatch):
    memory = FirestoreStore(Settings(quota_limit=1), use_memory=True)
    monkeypatch.setattr(service.products, "store", memory)
    monkeypatch.setattr(service, "store", memory)
    monkeypatch.setenv("BRIGHTDATA_API_KEY", "")
    document = service.app.openapi()
    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(transport=transport, base_url="https://demo.run.app") as client:
        for schema_path, url, params, status in [
            ("/v1/orders/{order_id}", "/v1/orders/unknown", None, 404),
            ("/v1/orders", "/v1/orders", {"start_date": "2026-07-31", "end_date": "2026-07-01"}, 400),
            ("/v1/products/{product_id}", "/v1/products/not-numeric", None, 422),
            ("/v1/products/{product_id}", "/v1/products/123", None, 503),
            ("/v1/products/{product_id}", "/v1/products/123", None, 429),
        ]:
            response = await client.get(url, params=params)
            assert response.status_code == status, (url, response.text)
            _validate_response(document, schema_path, response)
