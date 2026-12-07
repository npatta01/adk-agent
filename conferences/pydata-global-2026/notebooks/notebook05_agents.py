"""Workshop agents and public tool evidence used in Notebook 5."""

import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from httpx import HTTPStatusError

ROOT = Path(__file__).resolve().parents[3]
for path in (ROOT, ROOT / "future/product/skills/product-shopping/scripts"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from product_catalog import get_product_details as fetch_product_details, search_products
from workshop.runtime import setup_workshop

from pydata_course.live import run_adk_turn_live

DEMO_ORDERS = {
    "WM-DEMO-1004": {"order_id": "WM-DEMO-1004", "status": "processing"},
    "WM-DEMO-1005": {"order_id": "WM-DEMO-1005", "status": "shipped"},
    "WM-DEMO-1006": {"order_id": "WM-DEMO-1006", "status": "delivered", "delivered_at": "2026-12-04"},
}

TOOL_SIGNATURES = {
    "products": "search_products(query: str); get_product_details(product_id: str), using an ID from search.",
    "orders": "get_order(order_id: str); get_tracking(order_id: str), for a shipped order.",
}

CATALOG_FIELDS = {
    "product_id", "name", "price", "currency", "availability", "seller", "brand",
    "rating", "review_count", "specifications", "description", "error",
}
ORDER_FIELDS = {"order_id", "status", "delivered_at", "estimated_arrival", "error"}


def get_order(order_id: str) -> dict:
    """Read a synthetic order's status using the exact order ID."""
    return dict(DEMO_ORDERS.get(order_id, {"order_id": order_id, "error": "not_found"}))


def get_tracking(order_id: str) -> dict:
    """Read the tracking estimate of a shipped synthetic order."""
    if order_id == "WM-DEMO-1005":
        return {"order_id": order_id, "estimated_arrival": "2026-12-09"}
    return {"order_id": order_id, "error": "tracking_unavailable"}


def get_product_details(product_id: str) -> dict:
    """Read one product's details using an ID returned by search."""
    try:
        return fetch_product_details(product_id)
    except RuntimeError as error:
        cause = error.__cause__
        if isinstance(cause, HTTPStatusError) and cause.response.status_code == 404:
            return {"product_id": product_id, "error": "not_found"}
        raise


def make_agents():
    runtime = setup_workshop("pydata-05-evaluate")
    return runtime, {
        "products": Agent(
            name="notebook05_product_agent",
            model=runtime.model,
            instruction=(
                "You are a helpful shopping assistant. Use catalog tools when needed, "
                "use only returned product IDs for details, and identify missing data."
            ),
            tools=[search_products, get_product_details],
        ),
        "orders": Agent(
            name="notebook05_order_agent",
            model=runtime.model,
            instruction=(
                "Use the tools before stating order facts. Check tracking for a shipped order "
                "when arrival is requested. Disclose not-found results and present estimates as estimates."
            ),
            tools=[get_order, get_tracking],
        ),
    }


def _public_text(text):
    text = re.sub(r"https?://[^\s)>\]]+", "[link omitted]", text)
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[email omitted]", text)
    return re.sub(r"\b(?:sk-(?:proj-|or-v1-)?|AIza)[\w-]{15,}\b", "[token omitted]", text)


def _public(value):
    if isinstance(value, str):
        return _public_text(value)
    if isinstance(value, list):
        return [_public(item) for item in value]
    if isinstance(value, dict):
        return {_public_text(key): _public(item) for key, item in value.items()}
    return value


def _tool_facts(response):
    payload = response.response or {}
    if response.name == "search_products":
        facts = {"products": [
            {key: value for key, value in product.items() if key in CATALOG_FIELDS}
            for product in payload.get("products", [])
        ]}
    else:
        fields = ORDER_FIELDS if response.name in ("get_order", "get_tracking") else CATALOG_FIELDS
        facts = {key: value for key, value in payload.items() if key in fields}
    return {"name": response.name, "result": facts}


class EvidenceRunner(InMemoryRunner):
    async def run_debug(self, *args, **kwargs):
        with redirect_stdout(StringIO()):
            events = await super().run_debug(*args, **kwargs)
        self.tool_results = [
            _tool_facts(response) for event in events for response in event.get_function_responses()
        ]
        return events


async def run_turn(runtime, runner, prompt, session_id, trace_name):
    turn = await run_adk_turn_live(
        runtime, runner, prompt, session_id=session_id, trace_name=trace_name,
    )
    return _public({
        "prompt": prompt, "tool_calls": turn["tool_calls"],
        "tool_results": runner.tool_results, "answer": turn["answer"],
    })
