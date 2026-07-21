from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from walmart_demo.app import create_app
from walmart_demo.config import Settings
from walmart_demo.errors import InvalidRequest, ProviderFailure
from walmart_demo.order_service import OrderService
from walmart_demo.product_cleaner import clean_product
from walmart_demo.product_service import ProductService


@asynccontextmanager
async def mcp_session(app, headers: dict[str, str]) -> AsyncIterator[ClientSession]:
    transport = httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://127.0.0.1:8000",
            headers=headers,
        ) as http_client:
            async with streamable_http_client(
                "http://127.0.0.1:8000/mcp",
                http_client=http_client,
            ) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    yield session


@pytest.mark.asyncio
async def test_mcp_initialization_is_public(settings, product_service, order_service):
    app = create_app(settings, product_service, order_service)
    async with mcp_session(app, {}) as session:
        result = await session.list_tools()

    assert len(result.tools) == 4


@pytest.mark.asyncio
async def test_public_mcp_accepts_cloud_run_host(
    settings, product_service, order_service
):
    app = create_app(settings, product_service, order_service)
    transport = httpx.ASGITransport(app=app)
    base_url = "https://walmart-demo-api-123456.us-east1.run.app"

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=transport,
            base_url=base_url,
        ) as http_client:
            async with streamable_http_client(
                f"{base_url}/mcp", http_client=http_client
            ) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    result = await session.list_tools()

    assert len(result.tools) == 4


@pytest.mark.asyncio
async def test_mcp_lists_exactly_four_tools(
    settings, product_service, order_service, auth_headers
):
    app = create_app(settings, product_service, order_service)
    async with mcp_session(app, auth_headers) as session:
        result = await session.list_tools()

    assert {tool.name for tool in result.tools} == {
        "search_walmart_products",
        "get_walmart_product",
        "list_orders",
        "get_order",
    }
    search_tool = next(
        tool for tool in result.tools if tool.name == "search_walmart_products"
    )
    assert "tens of seconds" in (search_tool.description or "").lower()
    assert "permanently cached" in (search_tool.description or "").lower()
    product_tool = next(
        tool for tool in result.tools if tool.name == "get_walmart_product"
    )
    assert "permanently cached" in (product_tool.description or "").lower()


@pytest.mark.asyncio
@pytest.mark.parametrize("method", ["GET", "DELETE"])
async def test_canonical_mcp_endpoint_is_post_only(
    settings, product_service, order_service, auth_headers, method
):
    app = create_app(settings, product_service, order_service)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://127.0.0.1:8000",
        headers=auth_headers,
        follow_redirects=False,
    ) as client:
        response = await client.request(method, "/mcp")

    assert response.status_code == 405


@pytest.mark.asyncio
async def test_mcp_tools_match_rest_serialization(
    settings, product_service, order_service, auth_headers
):
    app = create_app(settings, product_service, order_service)
    transport = httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://127.0.0.1:8000",
            headers=auth_headers,
        ) as http_client:
            # Warm product calls so the REST and MCP results have identical cache flags.
            await http_client.get("/v1/products/search", params={"q": "dining table"})
            await http_client.get("/v1/products/22048376")

            rest_results = {
                "search_walmart_products": (
                    await http_client.get(
                        "/v1/products/search", params={"q": "dining table"}
                    )
                ).json(),
                "get_walmart_product": (
                    await http_client.get("/v1/products/22048376")
                ).json(),
                "list_orders": (
                    await http_client.get("/v1/orders")
                ).json(),
                "get_order": (
                    await http_client.get("/v1/orders/WM-DEMO-1001")
                ).json(),
            }

            async with streamable_http_client(
                "http://127.0.0.1:8000/mcp", http_client=http_client
            ) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    calls = {
                        "search_walmart_products": await session.call_tool(
                            "search_walmart_products", {"query": "dining table"}
                        ),
                        "get_walmart_product": await session.call_tool(
                            "get_walmart_product", {"product_id": "22048376"}
                        ),
                        "list_orders": await session.call_tool(
                            "list_orders", {}
                        ),
                        "get_order": await session.call_tool(
                            "get_order", {"order_id": "WM-DEMO-1001"}
                        ),
                    }

    for name, call in calls.items():
        assert call.isError is False
        serialized = [json.loads(content.text) for content in call.content]
        if not isinstance(rest_results[name], list):
            serialized = serialized[0]
        assert serialized == rest_results[name]


@pytest.mark.asyncio
async def test_cached_mcp_product_skips_provider_and_quota(
    settings, state_store, provider, order_service, auth_headers
):
    cached = clean_product(provider.product_payload, "22048376", cached=False)
    await state_store.put(
        "walmart:product:22048376", "product", cached.model_dump(mode="json")
    )
    service = ProductService(cache=state_store, quota=state_store, provider=provider)
    app = create_app(settings, service, order_service)

    async with mcp_session(app, auth_headers) as session:
        result = await session.call_tool(
            "get_walmart_product", {"product_id": "22048376"}
        )

    assert result.isError is False
    assert result.structuredContent["cached"] is True
    assert provider.product_ids == []
    assert (await state_store.read()).used == 0


class RaisingProductService:
    async def search(self, query: str):
        del query
        raise ProviderFailure("raw provider response with provider-secret")

    async def get_product(self, product_id: str):
        del product_id
        raise InvalidRequest("product ID is malformed")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("tool_name", "arguments", "message"),
    [
        (
            "search_walmart_products",
            {"query": "table"},
            ProviderFailure.default_message,
        ),
        (
            "get_walmart_product",
            {"product_id": "bad"},
            "product ID is malformed",
        ),
    ],
)
async def test_mcp_tool_errors_are_concise_domain_messages(
    settings, order_service, auth_headers, tool_name, arguments, message
):
    app = create_app(settings, RaisingProductService(), order_service)

    async with mcp_session(app, auth_headers) as session:
        result = await session.call_tool(tool_name, arguments)

    assert result.isError is True
    text = "\n".join(content.text for content in result.content if hasattr(content, "text"))
    assert message in text
    assert "Traceback" not in text
    assert "provider-secret" not in text


class UnexpectedFailureProductService:
    async def search(self, query: str):
        del query
        raise RuntimeError("upstream token SECRET-123")

    async def get_product(self, product_id: str):
        del product_id
        raise RuntimeError("upstream token SECRET-123")


@pytest.mark.asyncio
async def test_unexpected_mcp_tool_error_hides_detail_and_logs_no_traceback(
    settings,
    order_service,
    auth_headers,
    caplog: pytest.LogCaptureFixture,
):
    app = create_app(settings, UnexpectedFailureProductService(), order_service)

    with caplog.at_level(logging.ERROR):
        async with mcp_session(app, auth_headers) as session:
            result = await session.call_tool(
                "search_walmart_products", {"query": "table"}
            )

    text = "\n".join(
        content.text for content in result.content if hasattr(content, "text")
    )
    assert result.isError is True
    assert "An unexpected internal error occurred." in text
    assert "SECRET-123" not in text
    assert "upstream token" not in text
    assert "SECRET-123" not in caplog.text
    assert "upstream token" not in caplog.text
    assert "Traceback" not in caplog.text
    assert all(record.exc_info is None for record in caplog.records)


@pytest.mark.asyncio
async def test_app_lifespan_closes_internally_created_bright_data_client(
    monkeypatch: pytest.MonkeyPatch,
):
    closed = False

    class OwnedProvider:
        def __init__(self, settings: Settings) -> None:
            del settings

        async def aclose(self) -> None:
            nonlocal closed
            closed = True

    monkeypatch.setattr("walmart_demo.app.BrightDataClient", OwnedProvider)
    app = create_app(
        Settings(
            brightdata_api_key="provider-secret",
            use_memory_store=True,
        )
    )

    async with app.router.lifespan_context(app):
        assert closed is False

    assert closed is True


@pytest.mark.asyncio
async def test_app_does_not_close_injected_product_service_provider(
    settings, product_service, order_service
):
    closed = False

    async def close_provider() -> None:
        nonlocal closed
        closed = True

    product_service._provider.aclose = close_provider
    app = create_app(settings, product_service, order_service)

    async with app.router.lifespan_context(app):
        pass

    assert closed is False
