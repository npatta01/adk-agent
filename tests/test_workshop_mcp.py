import asyncio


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
    import workshop.mcp as mcp

    FakeToolset.instances.clear()
    monkeypatch.setattr(
        mcp,
        "_mcp_classes",
        lambda: (FakeToolset, FakeConnectionParams),
    )

    direct = mcp.order_tools_from_mcp()
    code = mcp.order_code_from_mcp()

    assert direct.tool_filter == ["list_orders", "get_order"]
    assert direct.connection_params.url.endswith("/mcp")
    assert code.tool_filter == ["execute"]
    assert code.connection_params.url.endswith("/mcp-code")

    asyncio.run(mcp.close_mcp_tools())
    assert direct.closed is True
    assert code.closed is True
