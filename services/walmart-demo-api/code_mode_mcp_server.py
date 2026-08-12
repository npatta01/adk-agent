"""Bounded FastMCP Code Mode surface for the ecommerce workshop."""

import asyncio
from datetime import date
from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.exceptions import NotFoundError, ToolError
from fastmcp.experimental.transforms.code_mode import (
    CodeMode,
    MontySandboxProvider,
)
from fastmcp.tools.base import Tool
from pydantic import Field

from orders_service import OrdersService
from product_service import ProductService


EXECUTE_DESCRIPTION = """Write one sandboxed Python program and return its final result.
Only `call_tool(name, params)` is available.
Available ecommerce tools:
- search_products(query: str): search first and return product rows.
- product_details(product_id: str): retrieve one full product record.
- list_orders(start_date: str | None = None, end_date: str | None = None): return ecommerce order summaries for inclusive ISO dates, sorted newest first. Each summary contains order_id, order_date, status, total, currency, and item_count.
- get_order(order_id: str): return one full ecommerce order record. The record includes order_id, order_date, status, total, currency, and items; each item includes name and quantity.
Use `await call_tool(...)`. Return only grounded data from these tools.
End the program with `return <json-serializable value>`.
Do not use `print()` as the program result; printed text is not returned to the agent.
"""
EXECUTION_TIMEOUT_SECONDS = 10.0
MAX_MEMORY_BYTES = 50_000_000
MAX_TOOL_CALLS = 6


def parse_optional_date(value: Any, field_name: str) -> date | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ToolError(f"{field_name} must be an ISO date in YYYY-MM-DD format.")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ToolError(
            f"{field_name} must be an ISO date in YYYY-MM-DD format."
        ) from exc


def require_non_empty_string(params: dict[str, Any], field_name: str) -> str:
    value = params.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise ToolError(f"{field_name} must be a non-empty string.")
    return value.strip()


class EcommerceCodeMode(CodeMode):
    """Code Mode whose ecommerce capabilities exist only inside `execute`."""

    def __init__(
        self,
        products: ProductService,
        orders: OrdersService,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.products = products
        self.orders = orders
        self.execution_timeout_seconds = EXECUTION_TIMEOUT_SECONDS

    def _make_execute_tool(self) -> Tool:
        products = self.products
        orders = self.orders
        max_tool_calls = self.max_tool_calls
        timeout_seconds = self.execution_timeout_seconds

        async def execute(
            code: Annotated[
                str,
                Field(
                    description=(
                        "Python async code that calls the prepared ecommerce tools "
                        "through call_tool(name, arguments)."
                    )
                ),
            ],
        ) -> Any:
            call_count = 0

            async def call_tool(
                tool_name: str,
                params: dict[str, Any],
            ) -> Any:
                nonlocal call_count
                call_count += 1
                if max_tool_calls is not None and call_count > max_tool_calls:
                    raise ToolError(
                        f"Tool call limit exceeded: at most {max_tool_calls} "
                        "call_tool() invocations are allowed per execute()."
                    )
                if not isinstance(params, dict):
                    raise ToolError("Tool parameters must be an object.")

                if tool_name == "search_products":
                    query = params.get("query")
                    if not isinstance(query, str) or not query.strip():
                        raise ToolError("Product search requires a non-empty query.")
                    return await products.search(query)

                if tool_name == "product_details":
                    product_id = params.get("product_id")
                    if not isinstance(product_id, str) or not product_id.strip():
                        raise ToolError("Product details require a product ID.")
                    return await products.get(product_id)

                if tool_name == "list_orders":
                    start_date = parse_optional_date(
                        params.get("start_date"), "start_date"
                    )
                    end_date = parse_optional_date(params.get("end_date"), "end_date")
                    return orders.list(start_date, end_date)

                if tool_name == "get_order":
                    order_id = require_non_empty_string(params, "order_id")
                    return orders.get(order_id)

                raise NotFoundError(f"Unknown tool: {tool_name}")

            try:
                return await asyncio.wait_for(
                    self.sandbox_provider.run(
                        code,
                        external_functions={"call_tool": call_tool},
                    ),
                    timeout=timeout_seconds,
                )
            except TimeoutError as exc:
                raise ToolError(
                    f"Code execution exceeded {timeout_seconds:g} seconds."
                ) from exc

        return Tool.from_function(
            fn=execute,
            name=self.execute_tool_name,
            description=self._build_execute_description(),
        )


def create_ecommerce_code_mode_server(
    products: ProductService,
    orders: OrdersService,
) -> FastMCP:
    """Create a bounded Code Mode server backed by the ecommerce services."""

    sandbox = MontySandboxProvider(
        limits={
            "max_duration_secs": EXECUTION_TIMEOUT_SECONDS,
            "max_memory": MAX_MEMORY_BYTES,
        }
    )
    code_mode = EcommerceCodeMode(
        products,
        orders,
        sandbox_provider=sandbox,
        discovery_tools=[],
        execute_tool_name="execute",
        execute_description=EXECUTE_DESCRIPTION,
        max_tool_calls=MAX_TOOL_CALLS,
    )
    server = FastMCP(
        "Ecommerce Teaching Demo Code Mode",
        transforms=[code_mode],
        mask_error_details=True,
    )

    return server
