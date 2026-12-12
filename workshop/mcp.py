"""Small MCP constructors whose real source can be shown in the notebooks."""

from __future__ import annotations

import os
from typing import Any

from .environment import get_catalog_base_url, is_loopback_url


MCP_ENDPOINT = os.getenv(
    "MCP_ENDPOINT",
    "https://ecommerce-demo-api-222609509207.us-east1.run.app/mcp",
)
MCP_CODE_ENDPOINT = os.getenv(
    "MCP_CODE_ENDPOINT",
    MCP_ENDPOINT.removesuffix("/mcp") + "/mcp-code",
)

_active_toolsets: list[Any] = []


def _direct_endpoint() -> str:
    """Resolve overrides after workshop setup has loaded its environment."""
    if endpoint := os.getenv("MCP_ENDPOINT"):
        if os.getenv("PYDATA_LOCAL_MODE") == "1" and not is_loopback_url(endpoint):
            raise RuntimeError(
                "Local mode refuses the remote MCP_ENDPOINT. Start workshop/local.py."
            )
        return endpoint
    return get_catalog_base_url() + "/mcp"


def order_tools_from_mcp():
    """Connect to only the two Order tools published by the MCP server."""

    from google.adk.tools.mcp_tool import (
        McpToolset,
        StreamableHTTPConnectionParams,
    )

    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=_direct_endpoint()),
        tool_filter=["list_orders", "get_order"],
    )
    _active_toolsets.append(toolset)
    return toolset


def order_code_from_mcp():
    """Discover detailed Order schemas, then run one bounded program."""

    from google.adk.tools.mcp_tool import (
        McpToolset,
        StreamableHTTPConnectionParams,
    )

    code_endpoint = os.getenv("MCP_CODE_ENDPOINT", "").strip()
    if os.getenv("PYDATA_LOCAL_MODE") == "1" and code_endpoint and not is_loopback_url(code_endpoint):
        raise RuntimeError(
            "Local mode refuses the remote MCP_CODE_ENDPOINT. Start workshop/local.py."
        )
    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=code_endpoint or _direct_endpoint().removesuffix("/mcp") + "/mcp-code"
        ),
        tool_filter=["search", "execute"],
    )
    _active_toolsets.append(toolset)
    return toolset


async def close_mcp_tools() -> None:
    """Close toolsets created by this kernel and forget them."""

    toolsets = list(dict.fromkeys(_active_toolsets))
    _active_toolsets.clear()
    for toolset in toolsets:
        await toolset.close()
