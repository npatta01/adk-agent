"""Small, inspectable catalog records for offline workshop runs.

The JSON file intentionally keeps evidence metadata beside the normalized
records.  Search and detail responses expose only the service's normal public
shape; missing values remain ``null`` rather than being guessed from a saved
answer or screenshot.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any


_DATA_DIR = Path(__file__).with_name("data")
_CACHE_PATH = _DATA_DIR / "recorded_catalog_cache.json"
_DETAILS_PATH = _DATA_DIR / "recorded_catalog_details.json"
_TEACHING_PATH = _DATA_DIR / "teaching_fixture_catalog.json"
_CACHE = json.loads(_CACHE_PATH.read_text(encoding="utf-8"))
_DETAILS = json.loads(_DETAILS_PATH.read_text(encoding="utf-8"))
_TEACHING = json.loads(_TEACHING_PATH.read_text(encoding="utf-8"))

# The recorded cache preserves the live workshop's TV and milk examples.  The
# separate teaching file adds the grocery searches used by Notebook 5c and the
# optional interactive shopping chat without implying that those values came
# from a fresh provider call.
for _query, _response in _TEACHING["searches"].items():
    _CACHE.setdefault(f"walmart:search:{_query}", _response)
_TEACHING_DETAILS = _TEACHING["details"]


def normalize_query(query: str) -> str:
    """Return the same whitespace/case normalization used by the live API."""

    return " ".join(query.casefold().split())


def _query_key(query: str) -> str | None:
    normalized = normalize_query(query)
    tokens = set(re.findall(r"[a-z0-9]+", normalized))
    if any(token.startswith("avocado") for token in tokens) and not {
        "oil",
        "toast",
        "dip",
        "powder",
        "extract",
    } & tokens:
        return "fresh hass avocado"
    if any(token.startswith("tortilla") for token in tokens) and not {
        "chips",
        "wrap",
    } & tokens:
        return "corn tortillas"
    if (
        "black" in tokens
        and any(token.startswith("bean") for token in tokens)
        and not any(
            token.startswith(("burger", "soup", "dip")) for token in tokens
        )
    ):
        return "canned black beans"
    if "oatly" in tokens and "milk" in tokens:
        return "oatly oat-based milk"
    if "milk" in tokens and ({"plant", "based"} & tokens or "oat" in tokens):
        return "plant-based milk"
    if (
        "55" in tokens
        and "4k" in tokens
        and ("television" in tokens or any(token.startswith("tv") for token in tokens))
        and "400" in tokens
    ):
        return "55-inch 4k tv under $400"
    return None


def search(query: str) -> list[dict[str, Any]]:
    """Return copied normalized records for a known demo query.

    Unknown queries deliberately return an empty list.  This keeps fixture
    runs deterministic and prevents the fixture from masquerading as a broad
    catalog provider.
    """

    key = _query_key(query)
    if key is None:
        return []
    response = _CACHE.get(f"walmart:search:{key}")
    return copy.deepcopy(response["products"] if response else [])


def get(product_id: str) -> dict[str, Any] | None:
    """Return one copied normalized record by its preserved numeric ID.

    The recorded cache did not retain every detail response that a model may
    choose from a search.  For TV search results, construct a deliberately
    sparse detail response from the saved summary so local comparisons remain
    deterministic and can truthfully report unavailable fields.  Grocery
    records in the teaching fixture have complete constructed details.
    """

    if product_id in _DETAILS:
        return copy.deepcopy(_DETAILS[product_id])
    if product_id in _TEACHING_DETAILS:
        return copy.deepcopy(_TEACHING_DETAILS[product_id])

    tv_response = _CACHE.get("walmart:search:55-inch 4k tv under $400")
    tv_product = next(
        (
            product
            for product in (tv_response or {}).get("products", [])
            if product.get("product_id") == product_id
        ),
        None,
    )
    if tv_product is not None:
        return {
            "product_id": product_id,
            "name": tv_product.get("name"),
            "url": tv_product.get("url"),
            "price": tv_product.get("price"),
            "currency": tv_product.get("currency", "USD"),
            # Search summaries do not establish these detail-only fields.
            "availability": None,
            "seller": None,
            "brand": None,
            "description": None,
            "images": [tv_product["image_url"]]
            if tv_product.get("image_url")
            else [],
            "category_path": [],
            "rating": tv_product.get("rating"),
            "review_count": tv_product.get("review_count"),
            "specifications": {},
        }
    return None
