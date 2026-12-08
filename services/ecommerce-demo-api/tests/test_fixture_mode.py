"""Regression coverage for the offline product-catalog fixture mode."""

from contextlib import asynccontextmanager

from ecommerce_demo_api import app as service
import httpx2 as httpx
import pytest
from fastapi import FastAPI
from ecommerce_demo_api.firestore_store import FirestoreStore
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from ecommerce_demo_api.mcp_server import CanonicalMcpPath, create_mcp_http_app, create_mcp_server
from ecommerce_demo_api.product_service import ProductService
from ecommerce_demo_api.config import Settings


def _fixture_products(monkeypatch):
    settings = Settings(product_catalog_mode="fixture")
    store = FirestoreStore(settings)
    products = ProductService(settings, store)

    async def provider_must_not_run(*_args, **_kwargs):
        raise AssertionError("fixture mode must not call the live provider")

    def firestore_must_not_run(*_args, **_kwargs):
        raise AssertionError("fixture mode must not initialize Firestore")

    monkeypatch.setattr(products, "provider_search", provider_must_not_run)
    monkeypatch.setattr(products, "provider_product", provider_must_not_run)
    monkeypatch.setattr(store, "_db", firestore_must_not_run)
    return settings, store, products


@pytest.mark.asyncio
async def test_fixture_mode_serves_tv_over_rest_and_mcp_without_live_dependencies(monkeypatch):
    settings, store, products = _fixture_products(monkeypatch)
    monkeypatch.setattr(service, "settings", settings)
    monkeypatch.setattr(service, "store", store)
    monkeypatch.setattr(service, "products", products)

    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(
        transport=transport, base_url="https://fixture.demo.run.app"
    ) as client:
        search = await client.get(
            "/v1/products/search", params={"q": "55-inch 4K TV under $400"}
        )
        unrelated = await client.get(
            "/v1/products/search", params={"q": "espresso machine"}
        )
        detail = await client.get("/v1/products/14566603957")
        missing_detail = await client.get("/v1/products/746999027")

    assert search.status_code == 200
    search_payload = search.json()
    assert search_payload["query"] == "55-inch 4k tv under $400"
    assert search_payload["count"] == 9
    assert len(search_payload["products"]) == 9
    assert {
        product["product_id"] for product in search_payload["products"]
    } >= {"14566603957", "19117160038"}
    assert detail.status_code == 200
    assert detail.json()["product_id"] == "14566603957"
    assert detail.json()["name"].startswith("TCL 55")
    assert unrelated.status_code == 200
    assert unrelated.json()["count"] == 0
    assert unrelated.json()["products"] == []
    assert missing_detail.status_code == 404
    assert store.used == 0

    mcp_server = create_mcp_server(products, service.orders, service.animal_facts)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        async with mcp_server.session_manager.run():
            yield

    mcp_app = FastAPI(lifespan=lifespan)
    mcp_app.add_route(
        "/mcp",
        CanonicalMcpPath(create_mcp_http_app(mcp_server)),
        methods=["POST"],
    )
    mcp_transport = httpx.ASGITransport(app=mcp_app)
    async with mcp_app.router.lifespan_context(mcp_app):
        async with httpx.AsyncClient(
            transport=mcp_transport, base_url="https://fixture.demo.run.app"
        ) as client:
            async with streamable_http_client(
                "https://fixture.demo.run.app/mcp", http_client=client
            ) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    mcp_search = await session.call_tool(
                        "search_products", {"query": "Oatly plant-based milk"}
                    )
                    mcp_detail = await session.call_tool(
                        "product_details", {"product_id": "14566603957"}
                    )

    assert mcp_search.is_error is False
    assert mcp_search.structured_content["query"] == "oatly plant-based milk"
    assert mcp_search.structured_content["count"] == 10
    assert len(mcp_search.structured_content["products"]) == 10
    assert mcp_detail.is_error is False
    assert mcp_detail.structured_content["product_id"] == "14566603957"
    assert store.used == 0
