"""Coverage for the endpoint-free grocery teaching fixture."""

from contextlib import asynccontextmanager
import json

import httpx2 as httpx
import pytest
from fastapi import FastAPI, HTTPException
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from ecommerce_demo_api.animal_facts_service import AnimalFactsService
from ecommerce_demo_api.code_mode_mcp_server import create_ecommerce_code_mode_server
from ecommerce_demo_api.config import Settings
from ecommerce_demo_api.firestore_store import FirestoreStore
from ecommerce_demo_api.mcp_server import (
    CanonicalMcpPath,
    create_mcp_http_app,
    create_mcp_server,
)
from ecommerce_demo_api.orders_service import OrdersService
from ecommerce_demo_api.product_service import ProductService


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("query", "count"),
    [
        ("fresh Hass avocado", 3),
        ("Hass avocados", 3),
        ("tortillas", 2),
        ("corn tortillas", 2),
        ("black beans", 2),
        ("canned black beans", 2),
        ("avocado oil", 0),
        ("tortilla chips", 0),
        ("black bean burgers", 0),
    ],
)
async def test_fixture_covers_notebook_5c_and_shopping_chat_queries(query, count):
    settings = Settings(product_catalog_mode="fixture")
    store = FirestoreStore(settings)
    products = ProductService(settings, store)

    async def no_provider(*_args, **_kwargs):
        raise AssertionError("fixture mode must not call the live provider")

    products.provider_search = no_provider
    products.provider_product = no_provider
    store._db = lambda: (_ for _ in ()).throw(  # type: ignore[method-assign]
        AssertionError("fixture mode must not initialize Firestore")
    )

    result = await products.search(query)

    assert result["count"] == count
    assert len(result["products"]) == count
    assert store.used == 0


@pytest.mark.asyncio
async def test_fixture_details_cover_all_teaching_records_and_tv_search_misses():
    settings = Settings(product_catalog_mode="fixture")
    store = FirestoreStore(settings)
    products = ProductService(settings, store)

    search_queries = (
        "55-inch 4K TV under $400",
        "fresh Hass avocado",
        "corn tortillas",
        "canned black beans",
    )
    for query in search_queries:
        result = await products.search(query)
        for summary in result["products"]:
            detail = await products.get(summary["product_id"])
            assert detail["product_id"] == summary["product_id"]
            assert detail["name"] == summary["name"]
            assert detail["price"] == summary["price"]
    # A milk search result intentionally remains a missing-detail example for
    # the product-research Skill's not-found guidance.
    with pytest.raises(HTTPException) as missing:
        await products.get("746999027")
    assert getattr(missing.value, "status_code", None) == 404
    assert store.used == 0


@asynccontextmanager
async def _mcp_session(products, orders):
    server = create_mcp_server(products, orders, AnimalFactsService())

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        async with server.session_manager.run():
            yield

    app = FastAPI(lifespan=lifespan)
    app.add_route(
        "/mcp",
        CanonicalMcpPath(create_mcp_http_app(server)),
        methods=["POST"],
    )
    transport = httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=transport, base_url="https://fixture.demo.run.app"
        ) as client:
            async with streamable_http_client(
                "https://fixture.demo.run.app/mcp", http_client=client
            ) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    yield session


@asynccontextmanager
async def _code_mode_session(products, orders):
    server = create_ecommerce_code_mode_server(products, orders)
    app = server.http_app(
        path="/",
        json_response=True,
        stateless_http=True,
        host_origin_protection=False,
    )
    transport = httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=transport, base_url="https://fixture-code.demo.run.app"
        ) as client:
            async with streamable_http_client(
                "https://fixture-code.demo.run.app/", http_client=client
            ) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    yield session


@pytest.mark.asyncio
async def test_fixture_mcp_and_code_mode_keep_catalog_misses_and_orders_local():
    settings = Settings(product_catalog_mode="fixture")
    store = FirestoreStore(settings)
    products = ProductService(settings, store)
    orders = OrdersService()

    async def no_provider(*_args, **_kwargs):
        raise AssertionError("fixture mode must not call the live provider")

    products.provider_search = no_provider
    products.provider_product = no_provider
    store._db = lambda: (_ for _ in ()).throw(  # type: ignore[method-assign]
        AssertionError("fixture mode must not initialize Firestore")
    )

    async with _mcp_session(products, orders) as session:
        search = await session.call_tool(
            "search_products", {"query": "espresso machine"}
        )
        missing = await session.call_tool(
            "product_details", {"product_id": "999999999"}
        )
        order = await session.call_tool("get_order", {"order_id": "WM-DEMO-1004"})

    assert search.is_error is False
    assert search.structured_content["count"] == 0
    assert missing.is_error is True
    assert order.is_error is False
    assert order.structured_content["status"] == "processing"

    code = """
search = await call_tool("search_products", {"query": "espresso machine"})
order = await call_tool("get_order", {"order_id": "WM-DEMO-1004"})
return {"search_count": search["count"], "order_status": order["status"]}
"""
    async with _code_mode_session(products, orders) as session:
        result = await session.call_tool("execute", {"code": code})

    assert result.is_error is False
    assert json.loads(result.content[0].text) == {
        "search_count": 0,
        "order_status": "processing",
    }
    assert store.used == 0
