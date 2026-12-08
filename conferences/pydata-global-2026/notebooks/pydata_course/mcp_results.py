"""Trim redundant text in the workshop's model-facing MCP results."""

import json
from typing import Any

from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.mcp_tool import McpTool


def _is_duplicate_text(block: Any, canonical: str) -> bool:
    # Keep blocks with annotations, media, or text that adds information.
    if not isinstance(block, dict) or block.keys() != {"type", "text"} or block["type"] != "text":
        return False
    try:
        return json.dumps(json.loads(block["text"]), sort_keys=True) == canonical
    except (TypeError, ValueError):
        return False


def remove_duplicate_mcp_text(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: Any,
) -> dict[str, Any] | None:
    """Keep structured results and drop text blocks that repeat the same JSON."""
    if not isinstance(tool, McpTool) or not isinstance(tool_response, dict):
        return None
    if any(tool_response.get(key) for key in ("isError", "is_error", "error")):
        return None
    structured = tool_response.get("structuredContent")
    blocks = tool_response.get("content")
    if not isinstance(structured, dict) or structured.get("error") or not isinstance(blocks, list):
        return None

    canonical = json.dumps(structured, sort_keys=True)
    remaining = [block for block in blocks if not _is_duplicate_text(block, canonical)]
    if len(remaining) == len(blocks):
        return None

    result = {key: value for key, value in tool_response.items() if key != "content"}
    if remaining:
        result["content"] = remaining
    return result
