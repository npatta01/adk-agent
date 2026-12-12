"""Small typed utilities for the Notebook 0 setup check."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sys
from time import sleep
from urllib.parse import quote


# Keep repository discovery and service transport out of participant cells.
_ROOT = next((path for path in (Path(__file__).resolve(), *Path(__file__).resolve().parents)
              if (path / "workshop/environment.py").is_file()), None)
if _ROOT is None:
    raise RuntimeError("Open Notebook 0 from the instructor's workshop repository.")
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import httpx
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai.types import GenerateContentConfig
from workshop.runtime import RunResult, run_agent as _run_agent, setup_workshop
from workshop.environment import get_catalog_base_url


_TRACE_NAME = "notebook0-setup-check"


@dataclass(frozen=True)
class Product:
    product_id: str
    name: str
    price: float | None


@dataclass(frozen=True)
class CatalogService:
    base_url: str

    def search_products(self, query: str) -> list[Product]:
        """Read product summaries from the existing teaching API."""
        try:
            response = httpx.get(
                f"{self.base_url.rstrip('/')}/v1/products/search",
                params={"q": query}, timeout=15,
            )
            response.raise_for_status()
            products = [
                Product(str(row["product_id"]), str(row["name"]),
                        float(row["price"]) if row.get("price") is not None else None)
                for row in response.json()["products"]
            ]
            if not products:
                raise ValueError("empty catalog result")
            return products
        except (httpx.HTTPError, KeyError, TypeError, ValueError):
            raise RuntimeError(
                "The catalog check failed. For local study, start "
                "`uv run --python 3.12 workshop/local.py`; on the Hub, "
                "rerun Notebook 0 after checking the workshop connection."
            ) from None


def get_openrouter_model() -> LiteLlm:
    """Load existing settings, enable Phoenix, and reuse the OpenRouter model."""
    runtime = setup_workshop(_TRACE_NAME)
    if not isinstance(runtime.model, LiteLlm) or not runtime.model.model.startswith("openrouter/"):
        raise RuntimeError(
            "The configured model is not an OpenRouter model. Set "
            "OPENROUTER_MODEL in .env.local or use the prepared Hub settings."
        )
    return runtime.model


def get_catalog_service() -> CatalogService:
    try:
        return CatalogService(get_catalog_base_url())
    except RuntimeError as error:
        raise RuntimeError(
            f"{error} For local study, use `uv run --python 3.12 workshop/local.py`; "
            "on the Hub, use the prepared workshop kernel."
        ) from None


async def run_agent(agent: Agent, prompt: str) -> RunResult:
    """Run one short setup turn with the existing ADK/Phoenix helper."""
    agent.generate_content_config = GenerateContentConfig(max_output_tokens=32)
    try:
        async with asyncio.timeout(45):
            return await _run_agent(agent, prompt, trace_name=_TRACE_NAME)
    except Exception:
        raise RuntimeError(
            "The agent call failed. Check OPENROUTER_API_KEY in .env.local and "
            "ensure the local launcher or prepared Hub connection is running."
        ) from None


def confirm_setup(products: list[Product], result: RunResult) -> None:
    """Require catalog data, a model reply, and this exact recorded model span."""
    if not products or not result.answer or not result.model_calls or not result.trace_url:
        raise RuntimeError("Complete the catalog and agent cells before the final check.")
    trace_id = result.trace_url.rsplit("/", 1)[-1]
    if re.fullmatch(r"[0-9a-f]{32}", trace_id) is None:
        raise RuntimeError(
            "A setup trace was not returned. Ensure the local launcher or the "
            "prepared Hub Phoenix connection is running, then rerun the agent cell."
        )
    runtime = setup_workshop(_TRACE_NAME)
    collector = os.environ["PHOENIX_COLLECTOR_ENDPOINT"].rstrip("/").removesuffix("/v1/traces")
    headers = {"Authorization": f"Bearer {os.environ['PHOENIX_API_KEY']}"} if os.getenv("PHOENIX_API_KEY") else {}
    try:
        for attempt in range(5):
            response = httpx.get(
                f"{collector}/v1/projects/{quote(runtime.project_name, safe='')}/spans",
                params={"trace_id": trace_id, "limit": 10}, headers=headers, timeout=5,
            )
            # Phoenix can create the project asynchronously when its first trace arrives.
            if response.status_code != 404:
                response.raise_for_status()
                spans = [span for span in response.json()["data"]
                         if span.get("context", {}).get("trace_id") == trace_id]
                if (any(span.get("name") == _TRACE_NAME for span in spans)
                        and any(span.get("span_kind") == "LLM" for span in spans)):
                    return
            if attempt < 4:
                sleep(2)
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        pass
    raise RuntimeError(
        "Phoenix has not confirmed this model trace. Ensure the local launcher "
        "or the prepared Hub Phoenix connection is running, then rerun Notebook 0."
    ) from None
