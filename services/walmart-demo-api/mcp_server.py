"""MCP tools backed by the same product and order services as REST."""

from datetime import date

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from orders_service import OrdersService
from product_service import ProductService


def create_mcp_server(products: ProductService, orders: OrdersService) -> FastMCP:
    mcp = FastMCP(
        "Walmart Teaching Demo",
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=False
        ),
    )
    mcp.settings.streamable_http_path = "/"

    @mcp.tool()
    async def search_walmart_products(query: str) -> dict:
        """Search Walmart products; uncached calls consume one quota unit."""
        return await products.search(query)

    @mcp.tool()
    async def get_walmart_product(product_id: str) -> dict:
        """Get one Walmart product; cached results do not consume quota."""
        return await products.get(product_id)

    @mcp.tool()
    def list_orders(
        start_date: date | None = None, end_date: date | None = None
    ) -> list[dict]:
        """List fake orders; omitted dates default to the last 30 days."""
        return orders.list(start_date, end_date)

    @mcp.tool()
    def get_order(order_id: str) -> dict:
        """Get one fake order linked to real Walmart product IDs."""
        return orders.get(order_id)

    return mcp


class CanonicalMcpPath:
    """Map public `/mcp` to FastMCP's internal root route."""

    def __init__(self, child):
        self.child = child

    async def __call__(self, scope, receive, send):
        scope = {**scope, "path": "/", "raw_path": b"/"}
        await self.child(scope, receive, send)
