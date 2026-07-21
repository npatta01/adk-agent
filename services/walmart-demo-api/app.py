"""Compact Walmart teaching API: REST, Swagger, MCP, Firestore cache and quota."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
from contextlib import asynccontextmanager
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from time import monotonic
from typing import Any, Mapping

import httpx
from fastapi import FastAPI, HTTPException, Path as ApiPath, Query, Response
from google.cloud import firestore_v1
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings


BRIGHT_DATA_URL = "https://api.brightdata.com/datasets/v3"
DATASET_ID = os.getenv("WALMART_DATASET_ID", "gd_l95fol7l1ru6rlo116")
QUOTA_LIMIT = min(int(os.getenv("QUOTA_LIMIT", "1000")), 1_000)
PROVIDER_TIMEOUT = int(os.getenv("PROVIDER_TIMEOUT_SECONDS", "180"))
USE_MEMORY_STORE = os.getenv("USE_MEMORY_STORE", "false").lower() == "true"

_orders = json.loads(Path(__file__).with_name("orders.json").read_text())
_memory_cache: dict[str, dict[str, Any]] = {}
_memory_used = 0
_memory_lock = asyncio.Lock()
_firestore: firestore_v1.AsyncClient | None = None


def _db() -> firestore_v1.AsyncClient:
    global _firestore
    if _firestore is None:
        _firestore = firestore_v1.AsyncClient(
            project=os.getenv("GCP_PROJECT") or None,
            database=os.getenv("FIRESTORE_DATABASE", "(default)"),
        )
    return _firestore


def _cache_document(key: str):
    document_id = hashlib.sha256(key.encode()).hexdigest()
    return _db().collection("cache_entries").document(document_id)


async def cache_get(key: str) -> dict[str, Any] | None:
    if USE_MEMORY_STORE:
        return _memory_cache.get(key)
    snapshot = await _cache_document(key).get()
    return (snapshot.to_dict() or {}).get("clean_response") if snapshot.exists else None


async def cache_put(key: str, kind: str, value: dict[str, Any]) -> None:
    if USE_MEMORY_STORE:
        _memory_cache[key] = value
        return
    await _cache_document(key).set(
        {
            "canonical_key": key,
            "kind": kind,
            "source": "bright_data",
            "created_at": firestore_v1.SERVER_TIMESTAMP,
            "clean_response": value,
        }
    )


async def quota_state() -> tuple[int, int]:
    if USE_MEMORY_STORE:
        return QUOTA_LIMIT, _memory_used
    snapshot = await _db().collection("service_state").document(
        "bright_data_quota"
    ).get()
    data = snapshot.to_dict() or {}
    return min(int(data.get("limit", QUOTA_LIMIT)), QUOTA_LIMIT), int(
        data.get("used", 0)
    )


async def reserve_quota() -> None:
    global _memory_used
    if USE_MEMORY_STORE:
        async with _memory_lock:
            if _memory_used >= QUOTA_LIMIT:
                raise HTTPException(429, "Bright Data quota exhausted")
            _memory_used += 1
        return

    document = _db().collection("service_state").document("bright_data_quota")

    @firestore_v1.async_transactional
    async def reserve(transaction):
        snapshot = await document.get(transaction=transaction)
        data = snapshot.to_dict() or {}
        limit = min(int(data.get("limit", QUOTA_LIMIT)), QUOTA_LIMIT)
        used = int(data.get("used", 0))
        if used >= limit:
            raise HTTPException(429, "Bright Data quota exhausted")
        transaction.set(document, {"limit": limit, "used": used + 1})

    await reserve(_db().transaction())


async def _bright_request(method: str, path: str, **kwargs) -> Any:
    api_key = os.getenv("BRIGHTDATA_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(503, "BRIGHTDATA_API_KEY is not configured")
    try:
        async with httpx.AsyncClient(timeout=PROVIDER_TIMEOUT) as client:
            response = await client.request(
                method,
                f"{BRIGHT_DATA_URL}/{path}",
                headers={"Authorization": f"Bearer {api_key}"},
                **kwargs,
            )
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Bright Data timed out") from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Bright Data request failed") from exc


async def _bright_search(query: str) -> list[dict[str, Any]]:
    trigger = await _bright_request(
        "POST",
        "trigger",
        params={
            "dataset_id": DATASET_ID,
            "include_errors": "true",
            "type": "discover_new",
            "discover_by": "keyword",
            "limit_per_input": "10",
        },
        json=[{"keyword": query, "domain": "https://www.walmart.com"}],
    )
    snapshot_id = trigger.get("snapshot_id") if isinstance(trigger, dict) else None
    if not snapshot_id:
        raise HTTPException(502, "Bright Data returned an invalid snapshot")

    deadline = monotonic() + PROVIDER_TIMEOUT
    while monotonic() < deadline:
        progress = await _bright_request("GET", f"progress/{snapshot_id}")
        status = progress.get("status") if isinstance(progress, dict) else None
        if status == "ready":
            result = await _bright_request(
                "GET", f"snapshot/{snapshot_id}", params={"format": "json"}
            )
            return result if isinstance(result, list) else []
        if status in {"failed", "error", "canceled", "cancelled"}:
            raise HTTPException(502, "Bright Data snapshot failed")
        await asyncio.sleep(1)
    raise HTTPException(504, "Bright Data timed out")


async def _bright_product(product_id: str) -> list[dict[str, Any]]:
    result = await _bright_request(
        "POST",
        "scrape",
        params={"dataset_id": DATASET_ID, "format": "json", "include_errors": "true"},
        json=[{"url": f"https://www.walmart.com/ip/{product_id}"}],
    )
    return result if isinstance(result, list) else []


def _first(record: Mapping[str, Any], *names: str) -> Any:
    return next((record[name] for name in names if record.get(name) is not None), None)


def _number(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(Decimal(str(value).strip().replace("$", "").replace(",", "")))
    except (InvalidOperation, ValueError):
        return None


def _product_id(record: Mapping[str, Any]) -> str | None:
    value = _first(record, "us_item_id", "sku", "product_id")
    return str(value) if value is not None else None


def clean_search(records: list[dict[str, Any]], query: str) -> dict[str, Any]:
    products = []
    for item in records:
        product_id, name = _product_id(item), _first(item, "name", "product_name", "title")
        if not product_id or not name:
            continue
        products.append(
            {
                "product_id": product_id,
                "name": str(name),
                "price": _number(_first(item, "price", "final_price")),
                "currency": item.get("currency") or "USD",
                "image_url": _first(item, "image_url", "main_image"),
                "url": _first(item, "url", "product_url"),
                "rating": _number(_first(item, "average_rating", "rating")),
                "review_count": _first(item, "number_of_reviews", "review_count"),
            }
        )
        if len(products) == 10:
            break
    return {"query": query, "count": len(products), "cached": False, "products": products}


def clean_product(records: list[dict[str, Any]], product_id: str) -> dict[str, Any]:
    item = next((row for row in records if _product_id(row) == product_id), None)
    if not item:
        raise HTTPException(404, "Product not found")
    images = item.get("images") or item.get("image_urls") or [item.get("main_image")]
    specs = item.get("specifications") or {}
    if isinstance(specs, list):
        specs = {str(x.get("name")): str(x.get("value")) for x in specs if x.get("name")}
    return {
        "product_id": product_id,
        "name": str(_first(item, "name", "product_name", "title") or "Unknown"),
        "url": _first(item, "url", "product_url"),
        "price": _number(_first(item, "price", "final_price")),
        "currency": item.get("currency") or "USD",
        "availability": _first(item, "availability", "availability_text"),
        "seller": _first(item, "seller", "seller_name"),
        "brand": item.get("brand"),
        "description": _first(item, "description", "short_description"),
        "images": [str(image) for image in images if image],
        "category_path": item.get("category_path") or item.get("breadcrumbs") or [],
        "rating": _number(_first(item, "average_rating", "rating")),
        "review_count": _first(item, "number_of_reviews", "review_count"),
        "specifications": specs,
        "cached": False,
    }


async def search_products_data(query: str) -> dict[str, Any]:
    query = " ".join(query.casefold().split())
    key = f"walmart:search:{query}"
    if cached := await cache_get(key):
        return {**cached, "cached": True}
    await reserve_quota()
    result = clean_search(await _bright_search(query), query)
    await cache_put(key, "search", result)
    return result


async def get_product_data(product_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9]{1,32}", product_id):
        raise HTTPException(400, "Invalid Walmart product ID")
    key = f"walmart:product:{product_id}"
    if cached := await cache_get(key):
        return {**cached, "cached": True}
    await reserve_quota()
    result = clean_product(await _bright_product(product_id), product_id)
    await cache_put(key, "product", result)
    return result


def list_orders_data(start: date | None = None, end: date | None = None) -> list[dict]:
    end = end or date.today()
    start = start or end - timedelta(days=30)
    if start > end:
        raise HTTPException(400, "start_date must not be after end_date")
    result = []
    for order in _orders:
        if start <= date.fromisoformat(order["order_date"]) <= end:
            result.append({key: value for key, value in order.items() if key not in {"items", "shipping_address"}})
    return sorted(result, key=lambda order: order["order_date"], reverse=True)


def get_order_data(order_id: str) -> dict:
    order = next((order for order in _orders if order["order_id"] == order_id), None)
    if not order:
        raise HTTPException(404, "Order not found")
    return order


async def _product_headers(response: Response, cached: bool) -> None:
    limit, used = await quota_state()
    response.headers.update(
        {
            "X-Cache": "HIT" if cached else "MISS",
            "X-Quota-Limit": str(limit),
            "X-Quota-Used": str(used),
            "X-Quota-Remaining": str(max(limit - used, 0)),
        }
    )


mcp = FastMCP(
    "Walmart Teaching Demo",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)
mcp.settings.streamable_http_path = "/"


@mcp.tool()
async def search_walmart_products(query: str) -> dict:
    """Search Walmart products; uncached calls consume one lifetime quota unit."""
    return await search_products_data(query)


@mcp.tool()
async def get_walmart_product(product_id: str) -> dict:
    """Get one Walmart product; cached results do not consume quota."""
    return await get_product_data(product_id)


@mcp.tool()
def list_orders(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    """List fake orders; omitted dates default to the last 30 days."""
    return list_orders_data(start_date, end_date)


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Get one fake order linked to real Walmart product IDs."""
    return get_order_data(order_id)


class CanonicalMcpPath:
    def __init__(self, child):
        self.child = child

    async def __call__(self, scope, receive, send):
        scope = {**scope, "path": "/", "raw_path": b"/"}
        await self.child(scope, receive, send)


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Walmart Teaching Demo API",
    version="1.0.0",
    description="Public teaching API with cached Walmart products and fake orders.",
    lifespan=lifespan,
)


@app.get("/v1/products/search")
async def search_products(response: Response, q: str = Query(min_length=1, max_length=120)):
    result = await search_products_data(q)
    await _product_headers(response, result["cached"])
    return result


@app.get("/v1/products/{product_id}")
async def get_product(response: Response, product_id: str = ApiPath(pattern=r"^[0-9]{1,32}$")):
    result = await get_product_data(product_id)
    await _product_headers(response, result["cached"])
    return result


@app.get("/v1/orders")
def list_order_route(start_date: date | None = None, end_date: date | None = None):
    return list_orders_data(start_date, end_date)


@app.get("/v1/orders/{order_id}")
def get_order_route(order_id: str):
    return get_order_data(order_id)


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}


app.add_route("/mcp", CanonicalMcpPath(mcp.streamable_http_app()), methods=["POST"])
