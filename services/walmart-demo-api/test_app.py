from contextlib import asynccontextmanager
from fnmatch import fnmatch
import json
import os
from pathlib import Path
import shlex
import subprocess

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


def _run_deploy_with_fake_commands(tmp_path, build_digest):
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    call_log = tmp_path / "calls.log"
    rendered_service = tmp_path / "rendered-service.yaml"

    fake_gcloud = fake_bin / "gcloud"
    fake_gcloud.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "${FAKE_CALL_LOG}"
if [[ "$1 $2" == "builds submit" ]]; then
  printf '%s\\n' "${FAKE_BUILD_ID}"
elif [[ "$1 $2 $3" == "builds describe ${FAKE_BUILD_ID}" ]]; then
  printf '%s\\n' "${FAKE_BUILD_DIGEST}"
elif [[ "$1 $2 $3" == "run services replace" ]]; then
  cp "$4" "${FAKE_RENDERED_SERVICE}"
fi
"""
    )
    fake_gcloud.chmod(0o755)

    fake_sops = fake_bin / "sops"
    fake_sops.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
printf 'sops %s\\n' "$*" >> "${FAKE_CALL_LOG}"
printf 'image: %s\\n' "${IMAGE}" > "${RENDERED_SERVICE}"
"""
    )
    fake_sops.chmod(0o755)

    env = {
        **os.environ,
        "PATH": f"{fake_bin}:{os.environ['PATH']}",
        "PROJECT_ID": "test-project",
        "REGION": "test-region",
        "SERVICE": "test-service",
        "FAKE_BUILD_ID": "build-123",
        "FAKE_BUILD_DIGEST": build_digest,
        "FAKE_CALL_LOG": str(call_log),
        "FAKE_RENDERED_SERVICE": str(rendered_service),
    }
    result = subprocess.run(
        [str(Path(__file__).with_name("deploy.sh"))],
        env=env,
        capture_output=True,
        text=True,
    )
    calls = call_log.read_text() if call_log.exists() else ""
    return result, calls, rendered_service


def test_deploy_script_pins_the_digest_from_its_cloud_build(tmp_path):
    digest = f"sha256:{'a' * 64}"

    result, calls, rendered_service = _run_deploy_with_fake_commands(
        tmp_path, digest
    )

    assert result.returncode == 0, result.stderr
    assert "builds submit" in calls
    assert "--suppress-logs" in calls
    assert "--format=value(id)" in calls
    assert "builds describe build-123" in calls
    assert "--format=value(results.images[0].digest)" in calls
    assert "artifacts docker images describe" not in calls
    assert rendered_service.read_text() == (
        "image: "
        f"test-region-docker.pkg.dev/test-project/walmart-demo/test-service@{digest}\n"
    )


def test_deploy_script_stops_before_rendering_for_an_invalid_digest(tmp_path):
    result, calls, rendered_service = _run_deploy_with_fake_commands(
        tmp_path, "not-a-digest"
    )

    assert result.returncode != 0
    assert "Could not resolve an immutable digest" in result.stderr
    assert "sops " not in calls
    assert "run services replace" not in calls
    assert not rendered_service.exists()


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
async def test_random_animal_fact_rest_endpoint_is_documented(monkeypatch):
    monkeypatch.setattr(
        service.animal_facts,
        "random_fact",
        lambda: {"animal": "Octopus", "fact": "Octopuses have three hearts."},
    )
    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(
        transport=transport, base_url="https://demo.run.app"
    ) as client:
        response = await client.get("/v1/animal-facts/random")
        openapi = (await client.get("/openapi.json")).json()

    assert response.status_code == 200
    assert response.json() == {
        "animal": "Octopus",
        "fact": "Octopuses have three hearts.",
    }
    operation = openapi["paths"]["/v1/animal-facts/random"]["get"]
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    model_name = schema["$ref"].rsplit("/", 1)[-1]
    model = openapi["components"]["schemas"][model_name]
    assert set(model["required"]) == {"animal", "fact"}
    assert model["properties"]["animal"]["type"] == "string"
    assert model["properties"]["fact"]["type"] == "string"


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


async def _call_product_tool(products, tool_name, arguments):
    test_mcp = create_mcp_server(products, service.orders, service.animal_facts)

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
                    return await session.call_tool(tool_name, arguments)


@pytest.mark.asyncio
async def test_mcp_search_normalizes_adverse_provider_values(monkeypatch):
    memory_store = FirestoreStore(service.settings, use_memory=True)
    monkeypatch.setattr(service.products, "store", memory_store)

    async def fake_search(_query):
        return [
            {
                "us_item_id": 123,
                "name": "Demo tablet",
                "price": "$19.95",
                "currency": 840,
                "image_url": 101,
                "url": 202,
                "average_rating": "4.25",
                "number_of_reviews": 7.5,
            }
        ]

    monkeypatch.setattr(service.products, "provider_search", fake_search)

    result = await _call_product_tool(
        service.products, "search_walmart_products", {"query": "demo tablet"}
    )

    assert result.isError is False
    assert result.structuredContent == {
        "query": "demo tablet",
        "count": 1,
        "cached": False,
        "products": [
            {
                "product_id": "123",
                "name": "Demo tablet",
                "price": 19.95,
                "currency": "840",
                "image_url": "101",
                "url": "202",
                "rating": 4.25,
                "review_count": "7.5",
            }
        ],
    }


@pytest.mark.asyncio
async def test_mcp_product_normalizes_adverse_legacy_cached_values():
    memory_store = FirestoreStore(service.settings, use_memory=True)
    await memory_store.put(
        "walmart:product:456",
        "product",
        {
            "product_id": 456,
            "name": 789,
            "url": 101,
            "price": "$29.50",
            "currency": 840,
            "availability": 1,
            "seller": 2,
            "brand": 3,
            "description": 4,
            "images": [5, "https://example.test/image.jpg"],
            "category_path": ["Home"],
            "rating": "4.5",
            "review_count": 12.5,
            "specifications": {"Width": 6},
            "cached": False,
        },
    )

    result = await _call_product_tool(
        service.ProductService(service.settings, memory_store),
        "get_walmart_product",
        {"product_id": "456"},
    )

    assert result.isError is False
    assert result.structuredContent == {
        "product_id": "456",
        "name": "789",
        "url": "101",
        "price": 29.5,
        "currency": "840",
        "availability": "1",
        "seller": "2",
        "brand": "3",
        "description": "4",
        "images": ["5", "https://example.test/image.jpg"],
        "category_path": ["Home"],
        "rating": 4.5,
        "review_count": "12.5",
        "specifications": {"Width": 6},
        "cached": True,
    }


@pytest.mark.asyncio
async def test_rest_search_normalizes_non_finite_fresh_provider_numbers(monkeypatch):
    memory_store = FirestoreStore(service.settings, use_memory=True)
    monkeypatch.setattr(service.products, "store", memory_store)
    monkeypatch.setattr(service, "store", memory_store)

    async def fake_search(_query):
        return [
            {
                "us_item_id": 789,
                "name": "Finite tablet",
                "price": "NaN",
                "average_rating": "1e9999",
            }
        ]

    monkeypatch.setattr(service.products, "provider_search", fake_search)
    transport = httpx.ASGITransport(app=service.app, raise_app_exceptions=False)

    async with httpx.AsyncClient(
        transport=transport, base_url="https://demo.run.app"
    ) as client:
        response = await client.get(
            "/v1/products/search", params={"q": "finite tablet"}
        )

    assert response.status_code == 200
    assert response.json()["products"][0]["price"] is None
    assert response.json()["products"][0]["rating"] is None
    cached = await memory_store.get("walmart:search:finite tablet")
    assert cached["products"][0]["price"] is None
    assert cached["products"][0]["rating"] is None


@pytest.mark.asyncio
async def test_mcp_product_normalizes_non_finite_legacy_cached_metadata():
    memory_store = FirestoreStore(service.settings, use_memory=True)
    await memory_store.put(
        "walmart:product:987",
        "product",
        {
            "product_id": "987",
            "name": "Legacy shelf",
            "price": float("inf"),
            "currency": "USD",
            "rating": float("nan"),
            "category_path": [
                {
                    "name": "Furniture",
                    "scores": [1.5, float("-inf")],
                }
            ],
            "specifications": {
                "Measurements": {
                    "width": 12.5,
                    "confidence": float("nan"),
                }
            },
            "cached": False,
        },
    )

    products = service.ProductService(service.settings, memory_store)
    result = await _call_product_tool(
        products,
        "get_walmart_product",
        {"product_id": "987"},
    )
    normalized = await products.get("987")

    assert result.isError is False
    assert normalized["price"] is None
    assert normalized["rating"] is None
    assert normalized["category_path"] == [
        {"name": "Furniture", "scores": [1.5, None]}
    ]
    assert normalized["specifications"] == {
        "Measurements": {"width": 12.5, "confidence": None}
    }
    assert result.structuredContent["price"] is None
    assert result.structuredContent["rating"] is None
    assert result.structuredContent["category_path"] == [
        {"name": "Furniture", "scores": [1.5, None]}
    ]
    assert result.structuredContent["specifications"] == {
        "Measurements": {"width": 12.5, "confidence": None}
    }
