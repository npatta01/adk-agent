import asyncio
import inspect

import pytest


def test_order_mcp_helpers_show_complete_teaching_construction():
    from workshop.mcp import order_code_from_mcp, order_tools_from_mcp

    direct_source = inspect.getsource(order_tools_from_mcp)
    code_source = inspect.getsource(order_code_from_mcp)

    for source in (direct_source, code_source):
        assert "McpToolset(" in source
        assert "StreamableHTTPConnectionParams(" in source
        assert "tool_filter=" in source
        assert "_toolset(" not in source

    assert '["list_orders", "get_order"]' in direct_source
    assert '["search", "execute"]' in code_source


class FakeConnectionParams:
    def __init__(self, *, url):
        self.url = url


class FakeToolset:
    instances = []

    def __init__(self, *, connection_params, tool_filter):
        self.connection_params = connection_params
        self.tool_filter = tool_filter
        self.closed = False
        self.__class__.instances.append(self)

    async def close(self):
        self.closed = True


def test_order_mcp_helpers_expose_only_the_teaching_tools(monkeypatch):
    pytest.importorskip(
        "mcp",
        reason="The workshop runtime requires the MCP dependency pinned in notebooks/requirements.txt",
    )

    import workshop.mcp as mcp
    from google.adk.tools import mcp_tool

    FakeToolset.instances.clear()
    monkeypatch.setattr(mcp_tool, "McpToolset", FakeToolset)
    monkeypatch.setattr(
        mcp_tool,
        "StreamableHTTPConnectionParams",
        FakeConnectionParams,
    )

    direct = mcp.order_tools_from_mcp()
    code = mcp.order_code_from_mcp()

    assert direct.tool_filter == ["list_orders", "get_order"]
    assert direct.connection_params.url.endswith("/mcp")
    assert code.tool_filter == ["search", "execute"]
    assert code.connection_params.url.endswith("/mcp-code")

    asyncio.run(mcp.close_mcp_tools())
    assert direct.closed is True
    assert code.closed is True
