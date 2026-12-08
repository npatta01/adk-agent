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
_CACHE = json.loads(_CACHE_PATH.read_text(encoding="utf-8"))
_DETAILS = json.loads(_DETAILS_PATH.read_text(encoding="utf-8"))


def normalize_query(query: str) -> str:
    """Return the same whitespace/case normalization used by the live API."""

    return " ".join(query.casefold().split())


def _query_key(query: str) -> str | None:
    normalized = normalize_query(query)
    tokens = set(re.findall(r"[a-z0-9]+", normalized))
    if "oatly" in tokens and "milk" in tokens:
        return "oatly oat-based milk"
    if "milk" in tokens and ({"plant", "based"} & tokens or "oat" in tokens):
        return "plant-based milk"
    if (
        "55" in tokens
        and "4k" in tokens
        and any(token.startswith("tv") for token in tokens)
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
    """Return one copied normalized record by its preserved numeric ID."""

    if product_id in _DETAILS:
        return copy.deepcopy(_DETAILS[product_id])
    return None
