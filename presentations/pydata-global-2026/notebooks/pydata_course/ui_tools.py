"""ADK tools that turn retrieved shopping records into notebook views."""

from typing import Any

from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool

from .live import show_trace_link
from .mcp_results import remove_duplicate_mcp_text

_SEARCH = "presentation.search"
_DETAILS = "presentation.details"

_PRODUCT_FIELDS = (
    "product_id", "name", "brand", "model", "price", "currency",
    "rating", "review_count", "reviews", "image_url", "url",
)
_DETAIL_FIELDS = _PRODUCT_FIELDS + (
    "description", "images", "availability", "seller", "specifications",
)


def _fields(record: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    return {key: record[key] for key in keys if key in record and record[key] is not None}


def remember_retrieval_result(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: Any,
) -> None:
    """Save catalog fields for cards in this ADK session."""
    if tool.name not in ("search_products", "get_product_details", "product_details"):
        return
    if not isinstance(tool_response, dict) or tool_response.get("error") or tool_response.get("isError"):
        return
    result = tool_response.get("structuredContent", tool_response)
    if not isinstance(result, dict):
        return

    state = tool_context.state
    if tool.name == "search_products":
        products = result.get("products")
        if isinstance(products, list):
            state[_SEARCH] = {
                "query": result.get("query") or args.get("query") or "Product search",
                "products": {
                    str(product["product_id"]): _fields(product, _PRODUCT_FIELDS)
                    for product in products
                    if isinstance(product, dict) and product.get("product_id")
                },
            }
    elif result.get("product_id"):
        product_id = str(result["product_id"])
        state[_DETAILS] = {**state.get(_DETAILS, {}), product_id: _fields(result, _DETAIL_FIELDS)}


# Save the catalog records first, then trim repeated text in the MCP result.
MCP_CARD_CALLBACKS = [remember_retrieval_result, remove_duplicate_mcp_text]


def present_search_results(product_ids: list[str], tool_context: ToolContext) -> dict[str, Any]:
    """Show a shopping shortlist as a carousel of product cards.

    Use distinct product IDs from the latest successful search_products call,
    in display order. Pass an empty list when that search found no matches.
    """
    search = tool_context.state.get(_SEARCH)
    if search is None:
        return {"error": "Run a product search before presenting results."}

    products = search["products"]
    if (not product_ids and products) or len(set(product_ids)) != len(product_ids):
        return {"error": "Select distinct IDs from the current search."}
    if any(product_id not in products for product_id in product_ids):
        return {"error": "Only IDs returned by the current search can be shown."}

    tool_context.actions.skip_summarization = True
    return {
        "view": "search_results",
        "query": search["query"],
        "products": [products[product_id] for product_id in product_ids],
    }


def present_product_details(product_id: str, tool_context: ToolContext) -> dict[str, Any]:
    """Show one product's photo, price, description, and available specifications.

    Pass the product ID from a product-details lookup in this session.
    """
    state = tool_context.state
    details = state.get(_DETAILS, {}).get(product_id)
    if details is None:
        return {"error": "Retrieve the product details before presenting this product."}

    summary = state.get(_SEARCH, {}).get("products", {}).get(product_id, {})
    tool_context.actions.skip_summarization = True
    return {"view": "product_details", "product": {**summary, **details}}


UI_TOOLS = (present_search_results, present_product_details)


def shopping_views(turn: dict[str, Any]) -> list[dict[str, Any]]:
    """Read the product views actually returned by presentation tools."""
    presenters = {tool.__name__ for tool in UI_TOOLS}
    return [
        response.response
        for event in turn["events"]
        for response in event.get_function_responses()
        if response.name in presenters and response.response and "view" in response.response
    ]


def show_shopping_turn(turn: dict[str, Any], *, photos: dict[str, str] | None = None) -> None:
    """Show tool calls, product cards, and the Phoenix link for one turn."""
    from IPython.display import HTML, display

    from .notebook_views import render_view

    calls = [call["name"] for call in turn["tool_calls"]]
    if calls:
        print(" → ".join(calls))

    views = shopping_views(turn)
    for view in views:
        display(HTML(render_view(view, photos)))

    if not views:
        print(turn["answer"] or "The agent returned no presentation view.")
    show_trace_link(turn)
