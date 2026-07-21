from contextlib import asynccontextmanager
from fnmatch import fnmatch
import json
from pathlib import Path
import shlex

import app as service
import httpx
import pytest
from fastapi import FastAPI
from firestore_store import FirestoreStore
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp_server import CanonicalMcpPath, create_mcp_server


def _active_dockerfile_copy_sources(dockerfile: str) -> list[str]:
    logical_lines = []
    continued = ""
    for line in dockerfile.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        continued += stripped
        if continued.endswith("\\"):
            continued = f"{continued[:-1]} "
            continue
        logical_lines.append(continued)
        continued = ""

    sources = []
    for line in logical_lines:
        instruction, separator, arguments = line.partition(" ")
        if not separator or instruction.casefold() != "copy":
            continue
        words = shlex.split(arguments)
        while words and words[0].startswith("--"):
            option = words.pop(0)
            arguments = arguments.lstrip()[len(option) :].lstrip()
        paths = json.loads(arguments) if arguments.startswith("[") else words
        sources.extend(paths[:-1])
    return sources


def test_dockerfile_packages_animal_facts_dataset():
    dockerfile = Path(__file__).with_name("Dockerfile").read_text()
    copy_sources = _active_dockerfile_copy_sources(dockerfile)

    assert any(
        source.rstrip("/") == "." or fnmatch("animal_facts.jsonl", source)
        for source in copy_sources
    )


def test_dockerfile_packaging_check_ignores_commented_copy_instructions():
    dockerfile = "# COPY *.py orders.json animal_facts.jsonl ./\n"

    assert _active_dockerfile_copy_sources(dockerfile) == []


@pytest.mark.parametrize(
    ("dockerfile", "expected_sources"),
    [
        ("COPY animal_facts.jsonl /app/\n", ["animal_facts.jsonl"]),
        ('COPY ["animal_facts.jsonl", "/app/"]\n', ["animal_facts.jsonl"]),
        ("COPY --chown=app *.py \\\n             animal_facts.jsonl /app/\n", ["*.py", "animal_facts.jsonl"]),
    ],
)
def test_dockerfile_packaging_check_accepts_active_copy_layouts(
    dockerfile, expected_sources
):
    assert _active_dockerfile_copy_sources(dockerfile) == expected_sources


def test_deploy_script_pins_the_built_image_by_digest():
    script = Path(__file__).with_name("deploy.sh").read_text()

    build = script.index("gcloud builds submit")
    resolve = script.index("gcloud artifacts docker images describe")
    render = script.index("envsubst < service.yaml")

    assert build < resolve < render
    assert 'IMAGE_TAG="${IMAGE_REPOSITORY}:latest"' in script
    assert 'IMAGE="${IMAGE_REPOSITORY}@${IMAGE_DIGEST}"' in script
    assert '[[ ! "${IMAGE_DIGEST}" =~ ^sha256:[0-9a-f]{64}$ ]]' in script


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
    assert "fake teaching-data orders" in list_orders.description.casefold()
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
    assert "fake teaching-data orders" in get_order.description.casefold()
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


@pytest.mark.asyncio
async def test_mcp_product_contract_accepts_nested_provider_metadata(monkeypatch):
    memory_store = FirestoreStore(service.settings, use_memory=True)
    monkeypatch.setattr(service.products, "store", memory_store)

    async def fake_product(product_id):
        return [
            {
                "us_item_id": product_id,
                "name": "Demo shelf",
                "category_path": [
                    "Home",
                    {"name": "Furniture", "url": "/cp/furniture/103150"},
                ],
                "specifications": {
                    "Dimensions": {"height": "10 in", "width": 5},
                    "Assembly required": False,
                },
            }
        ]

    monkeypatch.setattr(service.products, "provider_product", fake_product)
    test_mcp = create_mcp_server(
        service.products, service.orders, service.animal_facts
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        async with test_mcp.session_manager.run():
            yield

    test_app = FastAPI(lifespan=lifespan)
    test_app.add_route(
        "/mcp",
        CanonicalMcpPath(test_mcp.streamable_http_app()),
        methods=["POST"],
    )
    transport = httpx.ASGITransport(app=test_app)
    async with test_app.router.lifespan_context(test_app):
        async with httpx.AsyncClient(
            transport=transport, base_url="https://demo.run.app"
        ) as client:
            async with streamable_http_client(
                "https://demo.run.app/mcp", http_client=client
            ) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(
                        "get_walmart_product", {"product_id": "987654321"}
                    )
                    listed = await session.list_tools()

    assert result.isError is False
    assert result.structuredContent["specifications"] == {
        "Dimensions": {"height": "10 in", "width": 5},
        "Assembly required": False,
    }
    product_tool = next(
        tool for tool in listed.tools if tool.name == "get_walmart_product"
    )
    category_items = product_tool.outputSchema["properties"]["category_path"]["items"]
    breadcrumb_name = category_items["$ref"].rsplit("/", 1)[-1]
    breadcrumb_schema = product_tool.outputSchema["$defs"][breadcrumb_name]
    assert {option.get("type") for option in breadcrumb_schema["anyOf"]} == {
        "string",
        "object",
    }
