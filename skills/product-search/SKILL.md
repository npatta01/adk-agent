---
name: product-search
description: Find products, retrieve item details, and compare or recommend products using the workshop catalog.
metadata:
  adk_additional_tools:
    - search_products
    - product_details
---

# Product search

## Catalog operations

Use `search_products(query)` to discover candidates and `product_details(product_id)` to retrieve full item records. Both tools come from the workshop’s MCP server. Pass the shopper’s requirements as the search query and keep catalog product IDs exactly as returned.

## Procedure

1. Build the query from the shopper’s product type, must-have features, size or quantity, and budget. Carry forward relevant preferences they already shared. If they ask about a known catalog ID, go straight to details.
2. Check search results against the requirements. Exclude candidates that conflict with a requirement and use details to verify any missing field that determines whether the product qualifies. For “highly rated,” weigh both the rating and review count.
3. If too few candidates qualify, refine the query with different keywords while keeping the original requirements for the shortlist. Report how many matches you found.
4. For a comparison or recommendation, fetch details for each shortlisted item using its exact returned ID. Compare the fields that matter to the shopper and explain any recommendation using the returned records.
5. Give the product name, price and currency, and product link when available. Identify any requested fields the catalog left unknown. If the MCP tool reports that an item’s detail record is missing, say so and compare the records you could verify.

## ADK setup

Use the workshop’s configured `model` and load the skill with its MCP toolset.

```python
from google.adk.agents import Agent
from workshop.mcp import product_search_skill_from_mcp

agent = Agent(
    name="product_search_agent",
    model=model,
    instruction="Load and follow the product-search Skill for product requests.",
    tools=[product_search_skill_from_mcp()],
)
```

The helper uses the workshop’s `MCP_ENDPOINT` or `ORDER_API_BASE_URL` settings. At the end of the session, call `await close_mcp_tools()` from `workshop.mcp` to close the connection.
