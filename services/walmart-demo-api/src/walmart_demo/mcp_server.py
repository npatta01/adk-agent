"""MCP tools backed by the application's shared domain services."""

from __future__ import annotations

import inspect
import logging
from datetime import date
from functools import wraps
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from walmart_demo.errors import DomainError, ProviderFailure, ProviderTimeout
from walmart_demo.order_service import OrderService
from walmart_demo.product_service import ProductService


logger = logging.getLogger(__name__)
_INTERNAL_ERROR_MESSAGE = "An unexpected internal error occurred."


def _public_domain_error(exc: DomainError) -> DomainError:
    """Remove potentially sensitive upstream detail before MCP serialization."""

    if isinstance(exc, (ProviderFailure, ProviderTimeout)):
        return type(exc)(type(exc).default_message)
    return exc


def _tool_boundary(function):
    """Sanitize tool failures before FastMCP serializes exception text."""

    if inspect.iscoroutinefunction(function):

        @wraps(function)
        async def async_boundary(*args, **kwargs):
            try:
                return await function(*args, **kwargs)
            except DomainError as exc:
                raise _public_domain_error(exc) from None
            except Exception as exc:
                logger.error(
                    "Unexpected MCP tool failure",
                    extra={
                        "error_type": type(exc).__name__,
                        "tool_name": function.__name__,
                    },
                )
                raise RuntimeError(_INTERNAL_ERROR_MESSAGE) from None

        return async_boundary

    @wraps(function)
    def sync_boundary(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except DomainError as exc:
            raise _public_domain_error(exc) from None
        except Exception as exc:
            logger.error(
                "Unexpected MCP tool failure",
                extra={
                    "error_type": type(exc).__name__,
                    "tool_name": function.__name__,
                },
            )
            raise RuntimeError(_INTERNAL_ERROR_MESSAGE) from None

    return sync_boundary


def create_mcp_server(
    product_service: ProductService,
    order_service: OrderService,
) -> FastMCP:
    """Create the stateless MCP server over the supplied shared services."""

    mcp = FastMCP(
        "Walmart Teaching Demo",
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=False,
        ),
    )
    mcp.settings.streamable_http_path = "/"

    @mcp.tool()
    @_tool_boundary
    async def search_walmart_products(query: str) -> dict[str, Any]:
        """Search Walmart products. Results are permanently cached; an uncached call can take tens of seconds."""

        result = await product_service.search(query)
        return result.model_dump(mode="json")

    @mcp.tool()
    @_tool_boundary
    async def get_walmart_product(product_id: str) -> dict[str, Any]:
        """Get one Walmart product by decimal ID. Product data is permanently cached."""

        result = await product_service.get_product(product_id)
        return result.model_dump(mode="json")

    @mcp.tool()
    @_tool_boundary
    def list_orders(
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[dict[str, Any]]:
        """List demo orders by ISO-date range; omitted dates default to the last 30 days."""

        result = order_service.list_orders(start_date, end_date)
        return [order.model_dump(mode="json") for order in result]

    @mcp.tool()
    @_tool_boundary
    def get_order(order_id: str) -> dict[str, Any]:
        """Get one demo order by ID."""

        result = order_service.get_order(order_id)
        return result.model_dump(mode="json")

    return mcp
