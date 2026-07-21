import app as service
import httpx
import pytest
from firestore_store import FirestoreStore
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


@pytest.mark.asyncio
async def test_orders_and_swagger():
    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(transport=transport, base_url="https://demo.run.app") as client:
        orders = await client.get(
            "/v1/orders", params={"start_date": "2026-07-01", "end_date": "2026-07-31"}
        )
        assert orders.status_code == 200
        assert len(orders.json()) == 4
        assert (await client.get("/docs")).status_code == 200


@pytest.mark.asyncio
async def test_product_is_cached_without_spending_twice(monkeypatch):
    memory_store = FirestoreStore(service.settings, use_memory=True)
    monkeypatch.setattr(service.products, "store", memory_store)
    monkeypatch.setattr(service, "store", memory_store)
    calls = 0

    async def fake_product(product_id):
        nonlocal calls
        calls += 1
        return [{"us_item_id": product_id, "name": "Demo", "price": 12.5}]

    monkeypatch.setattr(service.products, "provider_product", fake_product)
    first = await service.products.get("123")
    second = await service.products.get("123")

    assert first["cached"] is False
    assert second["cached"] is True
    assert calls == 1
    assert memory_store.used == 1


@pytest.mark.asyncio
async def test_mcp_exposes_four_public_tools():
    transport = httpx.ASGITransport(app=service.app)
    async with service.app.router.lifespan_context(service.app):
        async with httpx.AsyncClient(transport=transport, base_url="https://demo.run.app") as client:
            async with streamable_http_client(
                "https://demo.run.app/mcp", http_client=client
            ) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()

    assert {tool.name for tool in tools.tools} == {
        "search_walmart_products",
        "get_walmart_product",
        "list_orders",
        "get_order",
    }
