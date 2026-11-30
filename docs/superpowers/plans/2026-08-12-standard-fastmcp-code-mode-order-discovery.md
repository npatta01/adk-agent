# Standard FastMCP Code Mode with Focused Order Discovery

> **Execution note:** Implement test-first, preserve `/mcp` and `/mcp-code`, and
> verify the deployed Cloud Run service before rerunning Notebook 03.

**Goal:** Replace the custom Code Mode catalog/dispatcher with standard FastMCP
registered tools and a two-call Order flow: detailed tagged search, then one
bounded execution.

**Architecture:** `/mcp-code` registers all four ecommerce capabilities as
ordinary tagged FastMCP tools. Standard `CodeMode` hides that catalog behind
`search` and `execute`. The workshop Order agent receives only those two
meta-tools, asks `search` for detailed `orders` results, and sends one program to
`execute`; internal Order payloads do not re-enter the model context.

**Runtime:** Python 3.12, FastMCP 3.4.6, MCP 1.29.0, Google ADK, pytest,
Jupyter/nbconvert, Cloud Run.

---

## Task 1: Lock the two-call contract in tests

**Files:**
- Modify: `services/ecommerce-demo-api/test_app.py`
- Modify: `tests/test_workshop_mcp.py`

1. Replace execute-only assertions with `search` + `execute` assertions.
2. Assert detailed `orders` search returns only `list_orders` and `get_order`,
   including their generated input schemas.
3. Assert unfiltered discovery still includes both Product and Order domains.
4. Assert one `execute` program can call both Order tools internally.
5. Assert the workshop `McpToolset` filter is exactly `search`, `execute`.
6. Run the focused tests and confirm they fail for the current implementation.

## Task 2: Replace the custom server with standard Code Mode

**Files:**
- Modify: `services/ecommerce-demo-api/code_mode_mcp_server.py`

1. Register `search_products` and `product_details` with the `products` tag.
2. Register `list_orders` and `get_order` with the `orders` tag.
3. Apply standard `CodeMode` with standard `Search(default_detail="detailed")`,
   the existing Monty limits, and no hand-maintained execute catalog.
4. Keep execute generic and preserve the internal tool-call cap.
5. Run the focused service tests to green.

## Task 3: Focus the ADK workshop client

**Files:**
- Modify: `workshop/mcp.py`
- Modify: `tests/test_workshop_mcp.py`

1. Expose only `search` and `execute` from `/mcp-code`.
2. Update the teaching docstring to explain focused discovery followed by one
   bounded program.
3. Run workshop MCP tests to green.

## Task 4: Update Notebook 03 and its teaching checks

**Files:**
- Modify: `scripts/build_simplified_workshop_notebooks.py`
- Modify: `tests/test_simplified_workshop_notebooks.py`
- Regenerate: `notebooks/03_order_agent_optimizations.ipynb`

1. Add notebook assertions for the visible `search` + `execute` surface.
2. Show the actual `McpToolset` source and a concise, domain-oriented system
   instruction that requests detailed `orders` discovery.
3. Explain the distinction between two model-visible MCP calls and hidden
   internal Order calls.
4. Replace stale custom-execute language and strengthen image takeaways.
5. Regenerate and run notebook-structure tests.

## Task 5: Verify, deploy, and execute the notebook

**Files:**
- Update generated notebook outputs and rendered HTML only after live checks pass.

1. Run the full service tests and relevant root tests.
2. Run a local MCP client smoke: catalog discovery, tagged detailed search, and
   one bounded Order execution.
3. Deploy the existing Cloud Run service with `deploy.sh`.
4. Verify health, direct `/mcp`, and the new public `/mcp-code` flow.
5. Execute Notebook 03 against the deployed endpoint, confirm Phoenix tracing,
   close MCP connections, and export the refreshed HTML.
6. Run `git diff --check`, inspect scoped diffs, and record deployment evidence.
