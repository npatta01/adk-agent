# Full-Catalog Code Mode with Focused Order Discovery

**Date:** 2026-08-12

## Objective

Replace the custom `/mcp-code` implementation with standard FastMCP Code Mode.
The Code Mode server must make the complete ecommerce catalog discoverable, while
the workshop Order agent discovers and uses only Order tools.

## Decisions

- Keep `/mcp` as the direct teaching surface. It continues to publish the normal
  ecommerce tools individually.
- Make `/mcp-code` a standard FastMCP Code Mode view over normally registered
  ecommerce tools.
- Tag each registered tool by domain. The initial catalog contains:
  - `search_products` and `product_details`, tagged `products`;
  - `list_orders` and `get_order`, tagged `orders`.
- Use Code Mode's standard discovery and execution tools. Do not maintain a
  second tool catalog inside the `execute` description.
- Give the ADK Order agent an `McpToolset` filtered to the standard Code Mode
  tools: `search`, `get_schema`, and `execute`.
- Instruct the Order agent to search the catalog with the `orders` tag before
  requesting schemas only for the matching Order tools.
- Accept three visible MCP calls for the normal path:
  1. `search` for Order tools;
  2. `get_schema` for the matched Order tool names;
  3. `execute` for one bounded program.
- Keep the system instruction domain-oriented and understandable. It must not
  enumerate the hidden tool catalog or prescribe a fixed list-then-detail flow.

## Architecture

```text
Normally registered FastMCP tools
  ├── products: search_products, product_details
  └── orders:   list_orders, get_order
                    │
                    ▼
          Standard FastMCP Code Mode
       search · get_schema · execute
                    │
                    ▼
       ADK Order-agent McpToolset filter
        search · get_schema · execute
                    │
                    ▼
             search(tags=["orders"])
                    │
                    ▼
       get_schema(matching Order names)
                    │
                    ▼
          execute(one bounded program)
```

The server owns one source of truth: the registered tools and their generated
schemas. Code Mode discovers those tools at runtime.

## Request Flow and Context

For the workshop's multi-step Order request:

1. The model receives only the `search`, `get_schema`, and `execute` meta-tool
   schemas—not the full ecommerce tool catalog.
2. It calls `search` with the `orders` tag.
3. The search result adds only matching Order tool names and brief descriptions
   to the model context.
4. It calls `get_schema` with only those matching names, adding only the selected
   Order schemas to context.
5. The model writes one bounded program and calls `execute` once.
6. Inside the sandbox, the program may call `list_orders` and `get_order`.
7. Intermediate Order payloads remain inside execution. Only the final returned
   value re-enters the model context.

This is behavioral domain focus, not an authorization boundary. The shared Code
Mode executor can technically reach the complete ecommerce catalog. A separate
scoped endpoint would be required if hard enforcement becomes necessary.

## Agent Instruction

The notebook should use a concise instruction with this intent:

```text
Help customers with order questions.

First search the MCP catalog for tools tagged orders. Request schemas only for
the matching Order tools. Then call execute once with a short program that
completes the request. Return only information produced by those tools.
```

The instruction must not assume that every request requires both Order tools.
For example, a request containing a known order ID may need only `get_order`.

## Server Changes

- Remove the custom `EcommerceCodeMode` dispatcher and its manually maintained
  `EXECUTE_DESCRIPTION` catalog.
- Register the four ecommerce capabilities as ordinary FastMCP tools backed by
  the existing `ProductService` and `OrdersService`.
- Add domain tags to those registrations.
- Apply standard `CodeMode` with the existing bounded Monty sandbox, timeout,
  memory limit, and maximum internal tool-call limit.
- Preserve the existing `/mcp-code` route so consumers do not need a new URL.

## Workshop Changes

- Update `order_code_from_mcp()` so its ADK `McpToolset` exposes `search`,
  `get_schema`, and `execute` instead of only `execute`.
- Update Notebook 03 to show:
  - the small `McpToolset` filter;
  - focused Order-tag discovery followed by selected schema loading;
  - one execution call;
  - the distinction between three model-visible MCP calls and hidden internal
    Order calls;
  - a Phoenix trace and a short observation emphasizing context behavior.
- Replace language claiming that Code Mode makes one total MCP call. Say that it
  uses one `execute` call after focused discovery.

## Error Behavior

- If discovery finds no Order tools, the agent should report that the capability
  is unavailable and must not call `execute`.
- Invalid generated programs, unknown tool names, timeouts, memory overruns, and
  excess internal calls remain bounded server errors.
- The agent reports missing returned information plainly instead of inventing it.

## Verification

Before redeployment:

1. Verify `/mcp` still exposes the expected direct ecommerce tools.
2. Verify `/mcp-code` exposes standard Code Mode meta-tools rather than the
   direct catalog.
3. Verify an unfiltered Code Mode search can discover both Product and Order
   tools.
4. Verify an `orders`-tagged search returns exactly `list_orders` and
   `get_order`, then verify `get_schema` returns their generated schemas.
5. Verify one `execute` program can call both Order tools and returns only its
   final JSON-serializable result.
6. Verify Product tools remain available to a Product-focused Code Mode client.
7. Execute Notebook 03 with the fixed Order request and confirm its trace shows
   focused discovery, selected schema loading, and one execution call.
8. Confirm the notebook closes its MCP connections and retains executed output.

## Out of Scope

- Hard authorization that prevents an Order agent from naming Product tools
  inside `execute`.
- A separate Order-only Code Mode endpoint.
- Product notebook redesign.
- Adding Store or Recipe tools to the current server solely for illustration.
