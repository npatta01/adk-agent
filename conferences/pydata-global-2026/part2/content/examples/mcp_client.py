"""Teaching source for the Python MCP slide; no call runs on import.

Uses the repository's pinned MCP 2.3.0 client API. Supply the configured
workshop MCP endpoint. This example has not made a live catalog call.
"""
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def inspect_catalog(mcp_url: str):
    async with streamable_http_client(mcp_url) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            available = await session.list_tools()
            print([tool.name for tool in available.tools])

            result = await session.call_tool(
                "search_products",
                {"query": "55-inch 4K TV under $400"},
            )
            return available, result
