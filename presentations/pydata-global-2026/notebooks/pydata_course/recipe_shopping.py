"""Look up a short recipe shopping list in the workshop catalog."""

import asyncio
from typing import Any

from .live import load_catalog_tools


async def shop_recipe_ingredients(ingredients: list[str]) -> dict[str, Any]:
    """Find catalog listings for up to three ingredients in a recipe.

    Args:
        ingredients: One to three short product search terms, such as
            "corn tortillas" or "canned black beans". Leave quantities and
            cooking instructions out of these search terms.
    """
    queries = {}
    for ingredient in ingredients:
        query = " ".join(ingredient.split())
        if query:
            queries.setdefault(query.casefold(), query)
    if not 1 <= len(queries) <= 3 or any(len(query) > 100 for query in queries):
        return {"error": "Provide one to three short ingredient search terms."}

    catalog = load_catalog_tools(timeout=660)

    async def find(ingredient: str) -> dict[str, Any]:
        try:
            result = await asyncio.to_thread(catalog.search_products, ingredient)
        except RuntimeError:
            return {"ingredient": ingredient, "products": [], "error": "Catalog lookup unavailable."}
        products = [product for product in result["products"] if product.get("product_id")]
        return {"ingredient": ingredient, "products": products[:2]}

    return {"ingredients": await asyncio.gather(*(find(query) for query in queries.values()))}
