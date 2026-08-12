"""Small MCP constructors whose real source can be shown in the notebooks."""

from __future__ import annotations

import os
from typing import Any


MCP_ENDPOINT = os.getenv(
    "MCP_ENDPOINT",
    "https://walmart-demo-api-k2yx3oubha-ue.a.run.app/mcp",
)
MCP_CODE_ENDPOINT = os.getenv(
    "MCP_CODE_ENDPOINT",
    MCP_ENDPOINT.removesuffix("/mcp") + "/mcp-code",
)

_active_toolsets: list[Any] = []


def _mcp_classes() -> tuple[type, type]:
    from google.adk.tools.mcp_tool import (
        McpToolset,
        StreamableHTTPConnectionParams,
    )

    return McpToolset, StreamableHTTPConnectionParams


def _toolset(*, url: str, names: list[str]):
    toolset_class, connection_class = _mcp_classes()
    toolset = toolset_class(
        connection_params=connection_class(url=url),
        tool_filter=names,
    )
    _active_toolsets.append(toolset)
    return toolset


def order_tools_from_mcp():
    """Connect to only the two Order tools published by the MCP server."""

    return _toolset(url=MCP_ENDPOINT, names=["list_orders", "get_order"])


def order_code_from_mcp():
    """Connect to one bounded code-execution tool for multi-step Order work."""

    return _toolset(url=MCP_CODE_ENDPOINT, names=["execute"])


async def close_mcp_tools() -> None:
    """Close toolsets created by this kernel and forget them."""

    toolsets = list(dict.fromkeys(_active_toolsets))
    _active_toolsets.clear()
    for toolset in toolsets:
        await toolset.close()
