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
async def test_mcp_exposes_five_documented_public_tools():
    transport = httpx.ASGITransport(app=service.app)
    async with service.app.router.lifespan_context(service.app):
        async with httpx.AsyncClient(transport=transport, base_url="https://demo.run.app") as client:
            async with streamable_http_client(
                "https://demo.run.app/mcp", http_client=client
            ) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    listed = await session.list_tools()
                    animal_fact = await session.call_tool("get_random_animal_fact", {})

    tools = {tool.name: tool for tool in listed.tools}
    assert set(tools) == {
        "search_walmart_products",
        "get_walmart_product",
        "list_orders",
        "get_order",
        "get_random_animal_fact",
    }

    search_query = tools["search_walmart_products"].inputSchema["properties"]["query"]
    assert "natural-language keywords" in search_query["description"].casefold()

    product_id = tools["get_walmart_product"].inputSchema["properties"]["product_id"]
    assert "numeric walmart item id returned by search" in product_id["description"].casefold()

    list_orders = tools["list_orders"]
    assert "inclusive" in list_orders.description.casefold()
    order_summary = list_orders.outputSchema["$defs"]["OrderSummary"]
    assert {
        "order_id",
        "order_date",
        "status",
        "total",
        "currency",
        "item_count",
    } <= set(order_summary["required"])

    get_order = tools["get_order"]
    assert "WM-DEMO-" in get_order.inputSchema["properties"]["order_id"]["description"]
    assert "items" in get_order.outputSchema["required"]

    random_fact = tools["get_random_animal_fact"]
    assert random_fact.inputSchema["properties"] == {}
    assert "randomly selected" in random_fact.description
    assert {"animal", "fact"} <= set(random_fact.outputSchema["required"])

    assert all(
        forbidden not in (tool.description or "").casefold()
        for tool in tools.values()
        for forbidden in ("quota", "cost")
    )
    assert animal_fact.isError is False
    assert animal_fact.structuredContent is not None
    assert animal_fact.structuredContent["animal"].strip()
    assert animal_fact.structuredContent["fact"].strip()
