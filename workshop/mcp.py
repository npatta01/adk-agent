"""Small MCP constructors whose real source can be shown in the notebooks."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any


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
        return endpoint
    if base_url := os.getenv("ORDER_API_BASE_URL"):
        return base_url.rstrip("/") + "/mcp"
    return MCP_ENDPOINT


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

    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=os.getenv("MCP_CODE_ENDPOINT")
            or _direct_endpoint().removesuffix("/mcp") + "/mcp-code"
        ),
        tool_filter=["search", "execute"],
    )
    _active_toolsets.append(toolset)
    return toolset


def product_search_skill_from_mcp():
    """Give the product-search Skill the catalog tools published by MCP."""
    from google.adk.skills import load_skill_from_dir
    from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
    from google.adk.tools.skill_toolset import SkillToolset

    skill_dir = Path(__file__).resolve().parents[1] / "skills" / "product-search"
    skill = load_skill_from_dir(skill_dir)
    catalog = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=_direct_endpoint(),
            sse_read_timeout=660,
        ),
        tool_filter=skill.frontmatter.metadata["adk_additional_tools"],
    )
    toolset = SkillToolset(skills=[skill], additional_tools=[catalog])
    _active_toolsets.append(catalog)
    return toolset


async def close_mcp_tools() -> None:
    """Close toolsets created by this kernel and forget them."""

    toolsets = list(dict.fromkeys(_active_toolsets))
    _active_toolsets.clear()
    for toolset in toolsets:
        await toolset.close()
