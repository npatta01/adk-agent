"""Run the product-search skill against the workshop catalog REST API."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DEFAULT_CATALOG_URL = "https://ecommerce-demo-api-222609509207.us-east1.run.app"
REQUEST_TIMEOUT_SECONDS = 200


def _get_json(path: str) -> dict:
    base_url = os.getenv("ORDER_API_BASE_URL", "").strip() or DEFAULT_CATALOG_URL
    request = Request(f"{base_url.rstrip('/')}{path}", headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = json.load(response)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise RuntimeError("The catalog returned invalid JSON.") from error
    if not isinstance(payload, dict):
        raise RuntimeError("The catalog did not return a JSON object.")
    return payload


def search_products(query: str) -> dict:
    """Search using the shopper's query and return catalog product summaries."""
    normalized = " ".join(query.split())
    if not normalized:
        raise ValueError("The search query must not be empty.")
    result = _get_json(f"/v1/products/search?{urlencode({'q': normalized})}")
    if not isinstance(result.get("products"), list):
        raise RuntimeError("The catalog did not return a product list.")
    return result


def product_details(product_id: str) -> dict:
    """Fetch the complete record for one catalog product ID."""
    if not re.fullmatch(r"[0-9]{1,32}", product_id):
        raise ValueError("The product ID must contain 1–32 digits.")
    try:
        result = _get_json(f"/v1/products/{product_id}")
    except HTTPError as error:
        if error.code != 404:
            raise
        error.close()
        return {"product_id": product_id, "error": "not_found"}
    if result.get("product_id") != product_id:
        raise RuntimeError("The catalog did not return the requested product ID.")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    search = commands.add_parser("search", help="Search the catalog.")
    search.add_argument("--query", required=True, help="The shopper's search query.")
    details = commands.add_parser("details", help="Fetch one complete product record.")
    details.add_argument("--product-id", required=True, help="The catalog product ID.")
    arguments = parser.parse_args(argv)

    try:
        if arguments.operation == "search":
            payload = search_products(arguments.query)
        else:
            payload = product_details(arguments.product_id)
    except HTTPError as error:
        error.close()
        message = f"The catalog returned HTTP {error.code}."
    except (OSError, HTTPException) as error:
        cause = error.reason if isinstance(error, URLError) else error
        if isinstance(cause, TimeoutError):
            message = "The catalog request timed out."
        else:
            message = "The catalog could not be reached or the connection ended early."
    except (RuntimeError, ValueError) as error:
        message = str(error)
    else:
        print(json.dumps(payload, ensure_ascii=False))
        return 0

    print(json.dumps({"error": message}), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
