"""ADK tools that turn retrieved shopping records into notebook views."""

from typing import Any

from google.adk.events import Event
from google.adk.runners import InMemoryRunner
from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool

from workshop.runtime import WorkshopRuntime

_SEARCH = "presentation.search"
_DETAILS = "presentation.details"
_ORDER_HISTORY = "presentation.order_history"
_ORDERS = "presentation.orders"

_PRODUCT_FIELDS = (
    "product_id", "name", "brand", "model", "price", "currency",
    "rating", "review_count", "reviews", "image_url", "url",
)
_DETAIL_FIELDS = _PRODUCT_FIELDS + (
    "description", "images", "availability", "seller", "specifications",
)
_ORDER_FIELDS = ("order_id", "order_date", "status", "total", "currency", "item_count")
_ORDER_ITEM_FIELDS = ("product_id", "name", "quantity", "unit_price", "subtotal", "currency")


def _fields(record: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    return {key: record[key] for key in keys if key in record and record[key] is not None}


def remember_retrieval_result(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: Any,
) -> None:
    """Keep display fields from retrieval in the current ADK session."""
    if isinstance(tool_response, dict):
        if tool_response.get("error") or tool_response.get("isError"):
            tool_response = None
        else:
            tool_response = tool_response.get("structuredContent", tool_response)
    state = tool_context.state
    if tool.name == "list_orders":
        rows = tool_response.get("result") if isinstance(tool_response, dict) else tool_response
        if not isinstance(rows, list) or not all(isinstance(row, dict) and row.get("order_id") for row in rows):
            state[_ORDER_HISTORY] = None
            return
        state[_ORDER_HISTORY] = {
            "start_date": args.get("start_date"),
            "end_date": args.get("end_date"),
            "orders": [_fields(row, _ORDER_FIELDS) for row in rows],
        }
        return
    if not isinstance(tool_response, dict):
        return

    if tool.name == "search_products":
        products = tool_response.get("products")
        if not isinstance(products, list):
            return
        state[_SEARCH] = {
            "query": tool_response.get("query") or args.get("query") or "Product search",
            "products": {
                str(product["product_id"]): _fields(product, _PRODUCT_FIELDS)
                for product in products
                if isinstance(product, dict) and product.get("product_id")
            },
        }
    elif tool.name in ("get_product_details", "product_details") and tool_response.get("product_id"):
        product_id = str(tool_response["product_id"])
        state[_DETAILS] = {**state.get(_DETAILS, {}), product_id: _fields(tool_response, _DETAIL_FIELDS)}
    elif tool.name == "get_order" and tool_response.get("order_id"):
        order_id = str(tool_response["order_id"])
        order = _fields(tool_response, _ORDER_FIELDS)
        order["items"] = [_fields(item, _ORDER_ITEM_FIELDS) for item in tool_response.get("items") or []]
        state[_ORDERS] = {**state.get(_ORDERS, {}), order_id: order}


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


def present_orders(tool_context: ToolContext) -> dict[str, Any]:
    """Show order history for a date range after a successful list_orders call.

    The view shows the retrieved orders with their dates, statuses, and totals.
    """
    history = tool_context.state.get(_ORDER_HISTORY)
    if history is None:
        return {"error": "Call list_orders for the requested dates before showing order history."}

    tool_context.actions.skip_summarization = True
    return {"view": "orders", **history}


def present_order_details(order_id: str, tool_context: ToolContext) -> dict[str, Any]:
    """Show one order's status, date, line items, and total.

    Pass the order ID returned by get_order in this session.
    """
    order = tool_context.state.get(_ORDERS, {}).get(order_id)
    if order is None:
        return {"error": "Retrieve the order before presenting it."}

    tool_context.actions.skip_summarization = True
    return {"view": "order", "order": order}


UI_TOOLS = (present_search_results, present_product_details, present_orders, present_order_details)


def _final_model_answers(events: list[Event]) -> list[str]:
    answers = []
    for event in events:
        if event.is_final_response() and event.content and event.content.role == "model":
            text = "".join(
                part.text for part in event.content.parts or [] if part.text and not part.thought
            )
            if text:
                answers.append(text)
    return answers


def show_ui_turn(events: list[Event], *, photos: dict[str, str] | None = None) -> None:
    """Print the tool calls and show the views returned by the agent's UI tools."""
    from IPython.display import HTML, display

    from .notebook_views import render_view

    calls = [call.name for event in events for call in event.get_function_calls()]
    if calls:
        print(" → ".join(calls))

    presenters = {tool.__name__ for tool in UI_TOOLS}
    views = [
        response.response
        for event in events
        for response in event.get_function_responses()
        if response.name in presenters and response.response and "view" in response.response
    ]
    for view in views:
        display(HTML(render_view(view, photos)))

    if not views:
        print("".join(_final_model_answers(events)) or "The agent returned no presentation view.")


class ShoppingRunner(InMemoryRunner):
    """Keep the ADK events for the notebook's presentation tools."""

    events: list[Event]

    async def run_debug(self, *args, **kwargs):
        kwargs["quiet"] = True
        self.events = await super().run_debug(*args, **kwargs)
        return self.events


async def run_adk_turn_live(
    runtime: WorkshopRuntime,
    runner: ShoppingRunner,
    prompt: str,
    *,
    session_id: str,
    trace_name: str,
) -> dict[str, str | bool]:
    """Trace the ADK turn while keeping its events available for the notebook views."""
    tracer = runtime.tracer_provider.get_tracer("pydata-course")
    with tracer.start_as_current_span(trace_name) as span:
        span.set_attribute("openinference.span.kind", "CHAIN")
        span.set_attribute("input.value", prompt)
        span.set_attribute("input.mime_type", "text/plain")
        span.set_attribute("session.id", session_id)
        events = await runner.run_debug(prompt, session_id=session_id, verbose=False)
        answers = _final_model_answers(events)
        span.set_attribute("output.value", answers[-1] if answers else "")
        span.set_attribute("output.mime_type", "text/plain")
        trace_id = format(span.get_span_context().trace_id, "032x")
    try:
        flush_ok = bool(runtime.tracer_provider.force_flush())
    except Exception:
        flush_ok = False
    return {
        "trace_url": f"{runtime.phoenix_url.rstrip('/')}/redirects/traces/{trace_id}",
        "phoenix_flush_ok": flush_ok,
    }


def show_shopping_turn(events: list[Event], result: dict[str, str | bool]) -> None:
    """Display one turn's response and its Phoenix link."""
    from IPython.display import Markdown, display

    show_ui_turn(events)
    display(Markdown(f"[Open this turn in Phoenix]({result['trace_url']})"))
    if not result["phoenix_flush_ok"]:
        print("Trace flush failed. The trace may not be available.")
